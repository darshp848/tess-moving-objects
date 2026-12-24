"""Second, independent measuring code for A24 (DECam single exposures). Own code, written 24 December 2026.
Star shape: elliptical Moffat (one shape per chip) plus a residual table (0.5 px grid) from isolated stars; fit of x, y, flux, sky.
Tie: header solution, then a polynomial correction to Gaia DR3 at the date, with a BP-RP term if the stars allow it.
Usage: a24_measure.py chips.json outdir [image ...]   then   a24_measure.py --join chips.json outdir out.json"""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,json,time,warnings,datetime as dt; import numpy as np, sep
from astropy.io import fits; from astropy.wcs import WCS; from astropy.table import Table
from scipy.ndimage import map_coordinates,spline_filter,gaussian_filter; from scipy.optimize import least_squares; from scipy.spatial import cKDTree
warnings.filterwarnings('ignore'); D2R=np.pi/180; OBJCOL=1.2; STEP=.5

class Psf:
    def __init__(s,a,b,th,beta,R): s.p=(a,b,th,beta); s.R=R; n=int(np.ceil((R+2)/STEP)); s.n=n; s.T=np.zeros((2*n+1,2*n+1)); s.c=None
    def __call__(s,dx,dy,k=1.):
        dx=dx/k; dy=dy/k; a,b,th,be=s.p; c,q=np.cos(th),np.sin(th); u=(dx*c+dy*q)/a; v=(-dx*q+dy*c)/b
        m=(be-1)/(np.pi*a*b)*(1+u*u+v*v)**-be
        if s.c is not None: m=m+map_coordinates(s.c,[dy/STEP+s.n,dx/STEP+s.n],order=3,prefilter=False,mode='nearest')
        return m/k**2
    def table(s,T): s.T=T; s.c=spline_filter(T,3)

def stamp(im,w,x,y,R):
    H,W=im.shape; i,j=int(round(x)),int(round(y)); r=int(np.ceil(R)); x0,x1,y0,y1=max(i-r,0),min(i+r+1,W),max(j-r,0),min(j+r+1,H)
    if x1-x0<5 or y1-y0<5: return None
    Y,X=np.mgrid[y0:y1,x0:x1]; m=((X-i)**2+(Y-j)**2<=R*R)&(w[y0:y1,x0:x1]>0); return X[m].astype(float),Y[m].astype(float),im[y0:y1,x0:x1][m],w[y0:y1,x0:x1][m]

def fit(P,st,x,y,scale=False,n=25,k=1.,maxmove=4.):
    """Gauss-Newton on x,y,(k); flux and sky linear. Returns dict or None."""
    X,Y,d,w=st; sw=np.sqrt(w); x0,y0=x,y; h=.05; f=None
    if len(X)<25: return None
    for it in range(n):
        p=P(X-x,Y-y,k); A=np.c_[p,np.ones_like(p)]; c=np.linalg.lstsq(A*sw[:,None],d*sw,rcond=None)[0]; f=c[0]
        gx=f*(P(X-x-h,Y-y,k)-P(X-x+h,Y-y,k))/(2*h); gy=f*(P(X-x,Y-y-h,k)-P(X-x,Y-y+h,k))/(2*h); J=[gx,gy,p,np.ones_like(p)]
        if scale: J.append(f*(P(X-x,Y-y,k+.02)-P(X-x,Y-y,k-.02))/.04)
        J=np.array(J).T*sw[:,None]; r=(d-A@c)*sw; N=J.T@J
        try: C=np.linalg.inv(N)
        except np.linalg.LinAlgError: return None
        s=C@(J.T@r); a,b=np.clip(s[:2],-.7,.7); x+=a; y+=b
        if scale: k=float(np.clip(k+np.clip(s[4],-.2,.2),.3,3))
        if np.hypot(x-x0,y-y0)>maxmove: return None
        if abs(a)+abs(b)<1e-3 and (not scale or abs(s[4])<2e-3): break
    p=P(X-x,Y-y,k); A=np.c_[p,np.ones_like(p)]; c=np.linalg.lstsq(A*sw[:,None],d*sw,rcond=None)[0]; r=(d-A@c)*sw
    return dict(x=x,y=y,f=c[0],sky=c[1],k=k,chi2=float((r@r)/(len(X)-4-scale)),C=C,ex=C[0,0]**.5,ey=C[1,1]**.5,ef=C[2,2]**.5,ek=C[4,4]**.5 if scale else None,r=d-A@c)

def width(P,st,q):
    """Width against stars: chi2 over a grid of widths, place and sky held, flux free, pixels inside 1.6 FWHM."""
    X,Y,d,w=st; K=np.arange(.3,3.01,.02); c=[]
    for k in K: p=P(X-q['x'],Y-q['y'],k); z=d-q['sky']; f=(w*p*z).sum()/(w*p*p).sum(); c.append((w*(z-f*p)**2).sum())
    c=np.array(c); i=c.argmin(); L=K[c<c[i]+1]; return dict(k=float(K[i]),ek=float((L[-1]-L[0])/2))

def forced(P,st,x,y):
    X,Y,d,w=st; p=P(X-x,Y-y); a,b,c=(w*p*p).sum(),(w*p).sum(),w.sum(); e=a*c-b*b
    return ((w*p*d).sum()*c-b*(w*d).sum())/e,(c/e)**.5

def mad(v): v=np.asarray(v); return 1.4826*np.median(abs(v-np.median(v)))

def build(im,w,S,R):
    """S: list of star places. Moffat shape = median of single fits; then residual table, 4 rounds."""
    q=[]
    for x,y in S[:60]:
        st=stamp(im,w,x,y,R)
        if st is None: continue
        X,Y,d,ww=st; sw=np.sqrt(ww); pk=d.max()-np.median(d)
        def res(v):
            a,b,t,be=np.exp(v[2]),np.exp(v[3]),v[4],1.2+np.exp(v[5]); c,s=np.cos(t),np.sin(t); u=((X-v[0])*c+(Y-v[1])*s)/a; z=(-(X-v[0])*s+(Y-v[1])*c)/b; m=(1+u*u+z*z)**-be
            A=np.c_[m,np.ones_like(m)]; return (d-A@np.linalg.lstsq(A*sw[:,None],d*sw,rcond=None)[0])*sw
        try: o=least_squares(res,[x,y,1.2,1.1,.3,.5],max_nfev=60)
        except Exception: continue
        a,b,t,be=np.exp(o.x[2]),np.exp(o.x[3]),o.x[4],1.2+np.exp(o.x[5])
        if a<b: a,b,t=b,a,t+np.pi/2
        # second moments style averaging that is free of the angle wrap
        q.append((np.sqrt(a*b),(a-b)/(a+b)*np.cos(2*t),(a-b)/(a+b)*np.sin(2*t),min(be,8)))
    g,e1,e2,be=np.median(q,0); e=np.hypot(e1,e2); th=.5*np.arctan2(e2,e1); P=Psf(g*np.sqrt((1+e)/(1-e)),g*np.sqrt((1-e)/(1+e)),th,be,R)
    good=list(S)
    for it in range(4):
        n=P.n; num=np.zeros((2*n+1,)*2); den=num.copy(); F=[]
        for x,y in good:
            st=stamp(im,w,x,y,R); o=fit(P,st,x,y) if st else None
            if o and o['f']>0: F.append((o,st))
        c2=np.array([o['chi2'] for o,_ in F]); rel=np.array([np.sqrt(np.mean((o['r']/o['f'])**2)) for o,_ in F]); ok=rel<np.median(rel)+4*max(mad(rel),1e-6)
        F=[F[i] for i in np.flatnonzero(ok)]; good=[(o['x'],o['y']) for o,_ in F]
        for o,(X,Y,d,ww) in F:
            r=np.clip(o['r']/o['f'],-.03,.03); W=np.minimum(ww*o['f']**2,1e7) ; gx,gy=(X-o['x'])/STEP+n,(Y-o['y'])/STEP+n; i,j=np.floor(gx).astype(int),np.floor(gy).astype(int); a,b=gx-i,gy-j
            for di,dj,z in((0,0,(1-a)*(1-b)),(1,0,a*(1-b)),(0,1,(1-a)*b),(1,1,a*b)): np.add.at(num,(j+dj,i+di),r*W*z); np.add.at(den,(j+dj,i+di),W*z)
        s=.6; T=gaussian_filter(num,s)/np.maximum(gaussian_filter(den,s),1e-9*den.max()+1e-30); g=np.mgrid[-n:n+1,-n:n+1]*STEP; T*=np.clip((R+.5-np.hypot(*g))/1.5,0,1); P.table(P.T+T)
    return P,good,float(np.median([o['chi2'] for o,_ in F]))

def design(x,y,col,deg,color):
    u,v=(np.asarray(x)-1023)/1023,(np.asarray(y)-2047)/2047; A=[np.ones_like(u),u,v]
    if deg>1: A+=[u*u,u*v,v*v]
    if color: A.append(np.asarray(col)-OBJCOL)
    return np.array(A).T
def solve(A,d,s):
    """Robust weighted fit; intrinsic scatter added until chi2 is 1; clip at 3.5 sigma."""
    ok=np.ones(len(d),bool); q=.005
    for it in range(12):
        W=1/(s**2+q**2); a=A[ok]*np.sqrt(W[ok])[:,None]; C=np.linalg.inv(a.T@a); c=C@(a.T@(d[ok]*np.sqrt(W[ok]))); r=d-A@c; dof=max(ok.sum()-A.shape[1],1); x2=(r[ok]**2*W[ok]).sum()/dof
        q=max(.002,np.sqrt(max(q*q*x2+(x2-1)*np.median(s[ok])**2*.5,0))); q=min(q,.2); new=abs(r)<3.5*np.maximum(np.sqrt(s**2+q*q),1.3*mad(r[ok])*.77)
        if (new==ok).all() and it>4: break
        ok=new
    return c,C*max(x2,1),ok,r,q

def measure(o,seed=1):
    t0=time.time(); rng=np.random.default_rng(seed); fi,fd,fw=o['paths']; H=fits.open(fi); h0,h=H[0].header,H[1].header; im=H[1].data.astype(np.float64); dq=fits.getdata(fd); iv=fits.getdata(fw).astype(np.float64); wcs=WCS(h)
    flags=[]; start=dt.datetime.fromisoformat(h0['DATE-OBS'][:26]); ex=float(h0['EXPTIME']); mid=start+dt.timedelta(seconds=ex/2); mjd=lambda t:(t-dt.datetime(1858,11,17)).total_seconds()/86400
    c1=(float(h0['MJD-OBS'])-mjd(start))*86400; c2=(float(h0['MJD-END'])-float(h0['MJD-OBS']))*86400-ex if 'MJD-END' in h0 else None
    bad=(dq>0)|~np.isfinite(im)|~(iv>0); im[~np.isfinite(im)]=0; Hh,Ww=im.shape
    bk=sep.Background(im.astype(np.float32),mask=bad,bw=64,bh=64); B=bk.back(); rm=bk.rms(); im=im-B; iv[bad]=0
    sep.set_extract_pixstack(3000000); cat,seg=sep.extract(im.astype(np.float32),1.5,err=rm.astype(np.float32),mask=bad,minarea=5,segmentation_map=True,deblend_cont=.002)
    # shot noise of bright pixels: is it in the inverse variance already?
    gain=float(h.get('GAINA',4)); sk=np.median(B); hi=(im>20*rm)&~bad; rat=np.median((1/iv[hi]-rm[hi]**2)/im[hi]) if hi.sum()>50 else 0
    var=np.where(iv>0,1/np.maximum(iv,1e-30),0)
    vv=np.median(var[~bad]); nr=np.median(rm)**2; calib=nr/vv # scale of the weights from the real pixel scatter
    if rat<.5/max(gain,1): var=var+np.clip(im,0,None)/gain
    w=np.where(iv>0,1/np.maximum(var,1e-30),0)
    # Gaia at the date
    G=Table.read(o['gaia'],format='ascii.csv').filled(np.nan); yr=2000+(mjd(mid)-51544.5)/365.25; T=yr-2016.0; g=lambda k:np.array(G[k],float)
    pr,pd=np.nan_to_num(g('pmra')),np.nan_to_num(g('pmdec')); dec=g('dec')+pd*T/3.6e6; ra=g('ra')+pr*T/3.6e6/np.cos(g('dec')*D2R)
    ge=np.hypot(g('ra_error'),np.nan_to_num(g('pmra_error'),nan=5)*T)/1e3,np.hypot(g('dec_error'),np.nan_to_num(g('pmdec_error'),nan=5)*T)/1e3
    mag,col=g('phot_g_mean_mag'),g('bp_rp'); near=(abs(dec-o['dec'])<.4)&(abs(ra-o['ra'])*np.cos(o['dec']*D2R)<.4); px,py=np.full(len(ra),-1e5),np.full(len(ra),-1e5)
    # chip filter first by linear distance, since the distortion terms diverge far away
    cr,cd=wcs.all_pix2world(1023,2047,0); near=(abs(dec-cd)<.2)&(abs(ra-cr)*np.cos(cd*D2R)<.2); px[near],py[near]=wcs.all_world2pix(ra[near],dec[near],0,quiet=True)
    on=(px>12)&(px<Ww-13)&(py>12)&(py<Hh-13)&np.isfinite(mag)
    # first shift: histogram of pairs
    tr=cKDTree(np.c_[cat['x'],cat['y']]); b=on&(mag<20); src=np.c_[px[b],py[b]]; A=[]
    for (a,c),L in zip(src,tr.query_ball_point(src,12)): A+= [(cat['x'][l]-a,cat['y'][l]-c) for l in L if cat['flux'][l]>0]
    A=np.array(A); n=cKDTree(A).query_ball_point(A,1.2,return_length=True); sh=np.median(A[np.hypot(*(A-A[n.argmax()]).T)<1.2],0); px+=sh[0]; py+=sh[1]
    allg=np.c_[px,py][near]; gt=cKDTree(allg); gm=mag[near]
    fl=np.sort(cat['flux'][(cat['flag']==0)])
    def alone(i,r): 
        L=[l for l in tr.query_ball_point((px[i],py[i]),r) ]; m=min(L,key=lambda l:np.hypot(cat['x'][l]-px[i],cat['y'][l]-py[i])) if L else None
        if m is None or np.hypot(cat['x'][m]-px[i],cat['y'][m]-py[i])>3: return None
        if any(l!=m and cat['flux'][l]>.02*cat['flux'][m] for l in L): return None
        return m
    ok=(cat['flag']==0)&(cat['flux']>0); fw=np.median(2.355*np.sqrt(cat['a']*cat['b'])[ok&(cat['flux']>np.percentile(cat['flux'][ok],70))]); fw=float(h.get('FWHM',fw)) if 1.5<float(h.get('FWHM',fw))<12 else fw
    R=max(7.,2.2*fw); I=[i for i in np.flatnonzero(on&(mag<21.2))]; m={i:alone(i,max(10,2.6*fw)) for i in I}; I=[i for i in I if m[i] is not None]
    def clean(i): l=m[i]; X,Y=int(cat['x'][l]),int(cat['y'][l]); r=int(1.3*fw)+1; return not bad[max(Y-r,0):Y+r+1,max(X-r,0):X+r+1].any()
    I=[i for i in I if clean(i)]; ox,oy=[float(v) for v in wcs.all_world2pix(o['ra'],o['dec'],0,quiet=True)]; ox+=sh[0]; oy+=sh[1]
    rmed=np.median(rm); sn=np.array([cat['flux'][m[i]]/(rmed*np.sqrt(np.pi)*fw) for i in I]); I=np.array(I)
    # shape stars: S/N above 60, the 90 nearest to the object
    k=sn>60
    if k.sum()<15: k=sn>np.sort(sn)[-min(25,len(sn))]
    K=I[k]; K=K[np.argsort(np.hypot(px[K]-ox,py[K]-oy))][:90]; bright=sorted(K,key=lambda i:-cat['flux'][m[i]]); P,used,pc=build(im,w,[(cat['x'][m[i]],cat['y'][m[i]]) for i in bright],R)
    # fit all Gaia stars
    S=[]
    for i in I:
        st=stamp(im,w,cat['x'][m[i]],cat['y'][m[i]],R); q=fit(P,st,cat['x'][m[i]],cat['y'][m[i]],True,n=8) if st else None
        if q is None or q['f']<=0 or not .75<q['k']<1.3 : continue
        q=fit(P,st,q['x'],q['y'])
        if q and q['f']/q['ef']>12: S.append((i,q['x'],q['y'],q['ex'],q['ey'],q['f']/q['ef'],q['chi2']))
    S=np.array(S); idx=S[:,0].astype(int); sr,sd=wcs.all_pix2world(S[:,1],S[:,2],0); cosd=np.cos(o['dec']*D2R); dE=(ra[idx]-sr)*cosd*3600; dN=(dec[idx]-sd)*3600
    # pixel -> sky scale at the object
    r0,d0=wcs.all_pix2world([ox,ox+1,ox],[oy,oy,oy+1],0); J=np.array([[(r0[1]-r0[0])*cosd,(r0[2]-r0[0])*cosd],[d0[1]-d0[0],d0[2]-d0[0]]])*3600; ps=np.sqrt(abs(np.linalg.det(J)))
    se=np.sqrt((J[0,0]*S[:,3])**2+(J[0,1]*S[:,4])**2+ge[0][idx]**2); sN=np.sqrt((J[1,0]*S[:,3])**2+(J[1,1]*S[:,4])**2+ge[1][idx]**2)
    c=col[idx]; hc=np.isfinite(c); ruwe=g('ruwe')[idx]; good=hc&(ruwe<1.4)&(se<.06)&(sN<.06)
    # held-out stars: faint, nearest to the object, never in the tie
    fa=np.flatnonzero(good&(S[:,5]<60)&(S[:,5]>12)&(mag[idx]>18.5)); fa=fa[np.argsort(np.hypot(S[fa,1]-ox,S[fa,2]-oy))][:min(6,max(0,(good.sum()-20)//4))]; use=good.copy(); use[fa]=False; u=np.flatnonzero(use)
    N=len(u); deg=2 if N>=40 else 1; clr=N>=25 and np.std(c[u])>.25
    def tie(deg,clr):
        A=design(S[u,1],S[u,2],c[u],deg,clr); e=solve(A,dE[u],se[u]); n=solve(A,dN[u],sN[u]); both=e[2]&n[2]; A=A[both]; return A,solve(A,dE[u][both],se[u][both]),solve(A,dN[u][both],sN[u][both]),both
    A,te,tn,both=tie(deg,clr)
    def sky(x,y,cl=OBJCOL):
        a=design([x],[y],[cl],deg,clr)[0]; r,d=wcs.all_pix2world(x,y,0); return float(r)+(a@te[0])/3600/cosd,float(d)+(a@tn[0])/3600,np.sqrt(a@te[1]@a),np.sqrt(a@tn[1]@a)
    res=lambda t:t[3][t[2]]; hold=[]
    for f in fa: r,d,_,_=sky(S[f,1],S[f,2],c[f]); hold.append(dict(gaia=str(G['source_id'][idx[f]]),G=round(float(mag[idx[f]]),2),sn=round(S[f,5],1),dE=round((r-ra[idx[f]])*cosd*3600,4),dN=round((d-dec[idx[f]])*3600,4),eE=round(se[f],4),eN=round(sN[f],4)))
    # the object: claimed place through the tie, search radius 1.0 arcsec
    for _ in range(3): r,d,_,_=sky(ox,oy); v=np.linalg.solve(J,[(o['ra']-r)*cosd*3600,(o['dec']-d)*3600]); ox+=v[0]; oy+=v[1]
    out=dict(image=o['image'],expnum=int(h0['EXPNUM']),ccd=str(h['DETPOS']).strip(),band=h0['FILTER'].split()[0],exptime=ex,utc_mid=mid.isoformat(timespec='milliseconds')+'Z',mjdobs_minus_dateobs_s=round(c1,3),mjdend_minus_exptime_s=None if c2 is None else round(c2,3),fwhm_arcsec=round(fw*ps,2),n_shape=len(used),shape_chi2=round(pc,2),n_gaia=int(len(A)),tie=f'poly{deg}'+('+color' if clr else ''),color_e=round(float(te[0][-1]),4) if clr else None,color_n=round(float(tn[0][-1]),4) if clr else None,scatter_e=round(float(np.std(res(te))),4),scatter_n=round(float(np.std(res(tn))),4),mad_e=round(mad(res(te)),4),mad_n=round(mad(res(tn)),4),holdout=hold,noise_over_iv=round(np.sqrt(calib),3))
    edge=min(ox,oy,Ww-1-ox,Hh-1-oy); out['edge_px']=round(float(edge),1)
    if edge<3: out['fail']='claimed place off the chip or within 3 px of its edge'; return out,None
    # other sources near: pixels of their segments are masked (not the segment on the object)
    R1=1./ps; Lm=set(np.unique(seg[max(int(oy)-1,0):int(oy)+2,max(int(ox)-1,0):int(ox)+2]))
    def masked(x,y):
        l=seg[int(round(y)),int(round(x))]; ww=w.copy() if False else None; r=int(R)+3; a,b=max(int(y)-r,0),max(int(x)-r,0); s=(slice(a,a+2*r+2),slice(b,b+2*r+2)); q=w[s].copy(); near=[z+1 for z in tr.query_ball_point((x,y),1.1*fw/2)]; q[(seg[s]>0)&(seg[s]!=l)&~np.isin(seg[s],near)]=0; return im[s],q,b,a
    gx=np.arange(-np.ceil(R1),np.ceil(R1)+.1,.5); sig=np.sqrt(calib) ; best=[]
    si,sw,bx,by=masked(ox,oy); 
    for ax in gx:
        for ay in gx:
            if np.hypot(ax,ay)<=R1:
                st=stamp(si,sw,ox+ax-bx,oy+ay-by,R)
                if st and len(st[0])>25: f,e=forced(P,st,ox+ax-bx,oy+ay-by); best.append((f/e,ox+ax,oy+ay))
    if not best: out['fail']='no usable pixels at the claimed place'; return out,None
    b=max(best); si,sw,bx,by=masked(b[1],b[2]); st=stamp(si,sw,b[1]-bx,b[2]-by,R); q=fit(P,st,b[1]-bx,b[2]-by,maxmove=3)
    if q is None: out['fail']=f'fit does not converge; best forced S/N {b[0]/sig:.1f}'; return out,None
    x,y=q['x']+bx,q['y']+by; st=stamp(si,sw,q['x'],q['y'],R); q=fit(P,st,q['x'],q['y']) or q; x,y=q['x']+bx,q['y']+by; qs=width(P,stamp(si,sw,q['x'],q['y'],1.6*fw),q)
    # empty places within 500 px: flux scatter, then copies
    free=[]; tries=0; Ro=R+1; segm=(seg>0)|bad
    while len(free)<160 and tries<20000:
        tries+=1; a,b_=x+rng.uniform(-500,500),y+rng.uniform(-500,500)
        if not(R+2<a<Ww-R-3 and R+2<b_<Hh-R-3) or np.hypot(a-x,b_-y)<2*R: continue
        r=int(1.2*fw)+1; s=(slice(int(b_)-r,int(b_)+r+2),slice(int(a)-r,int(a)+r+2))
        if segm[s].any(): continue
        free.append((a,b_))
    ff=[];cp=[]; n=0; amp=np.clip(q['f'],0,None)
    w2=np.where(segm,0,w)
    for a,b_ in free:
        s0=stamp(im,w2,a,b_,R)
        if s0 is None or len(s0[0])<40: continue
        ff.append(forced(P,s0,a,b_)[0]); m0=amp*P(s0[0]-a,s0[1]-b_); z=fit(P,(s0[0],s0[1],s0[2]+m0+rng.normal(size=len(m0))*np.sqrt(np.clip(m0,0,None)/gain),s0[3]),a+rng.uniform(-.3,.3),b_+rng.uniform(-.3,.3))
        n+=1
        if z: cp.append((z['x']-a,z['y']-b_,z['f']))
    ef=mad(ff) if len(ff)>30 else q['ef']*sig; shot=amp*np.sum(P(st[0]-q['x'],st[1]-q['y'])**3)/np.sum(P(st[0]-q['x'],st[1]-q['y'])**2)**2/gain; S_N=q['f']/np.sqrt(ef**2+shot)
    fE=np.sqrt(np.diag(J@q['C'][:2,:2]@J.T))*max(1,sig,np.sqrt(q['chi2'])); cE=cN=np.nan
    if len(cp)>30: z=np.array(cp)[:,:2]@J.T; cE,cN=mad(z[:,0]),mad(z[:,1])
    r,d,tE,tN=sky(x,y); eE,eN=np.nanmax([cE,fE[0]]),np.nanmax([cN,fE[1]])
    dd=np.hypot(*(np.mgrid[0:Hh,0:Ww][::-1]-np.array([x,y])[:,None,None])) if False else None; yy,xx=np.mgrid[max(int(y-R),0):int(y+R)+2,max(int(x-R),0):int(x+R)+2]; k=(xx<Ww)&(yy<Hh); yy,xx=yy[k],xx[k]; rr=np.hypot(xx-x,yy-y); near=dq[yy,xx]
    if (near[rr<=fw]>0).any(): flags.append('dq '+','.join(map(str,np.unique(near[(rr<=fw)&(near>0)])))+' within 1 FWHM (nearest %.1f px)'%rr[near>0].min())
    gd=np.hypot((ra-r)*cosd,dec-d)*3600; z=int(np.nanargmin(gd)); out['gaia_nearest']=[round(float(gd[z]),2),round(float(mag[z]),2)]
    if gd[z]<1.5: out['fail']=f'a fixed Gaia star (G {mag[z]:.1f}) lies {gd[z]:.2f} arcsec from the fitted source; the object is not separable'
    L=[(np.hypot(cat['x'][l]-x,cat['y'][l]-y)*ps,cat['flux'][l]/max(q['f'],1e-9)) for l in tr.query_ball_point((x,y),4/ps)]; L=[z for z in L if z[0]>.5*fw*ps]
    if L: flags.append('neighbour '+'; '.join('%.1f" flux ratio %.1f'%z for z in sorted(L)[:3]))
    off=((r-o['ra'])*cosd*3600,(d-o['dec'])*3600)
    if np.hypot(*off)>1: flags.append('fit ended more than 1.0 arcsec from the claimed place')
    out.update(ra_deg=round(r,7),dec_deg=round(d,7),rms_ra=round(float(np.hypot(eE,tE)),4),rms_dec=round(float(np.hypot(eN,tN)),4),centroid_e=round(float(eE),4),centroid_n=round(float(eN),4),copies_e=round(float(cE),4),copies_n=round(float(cN),4),fit_e=round(float(fE[0]),4),fit_n=round(float(fE[1]),4),tie_e=round(float(tE),4),tie_n=round(float(tN),4),n_copies=len(cp),sn=round(float(S_N),2),width_ratio=round(qs['k'],3) if qs else None,width_err=round(qs['ek'],3) if qs else None,chi2=round(q['chi2']/1.,3),x=round(x,3),y=round(y,3),off_e=round(off[0],3),off_n=round(off[1],3),flags=flags,note='',edge_px=round(float(min(x,y,Ww-1-x,Hh-1-y)),1),sec=round(time.time()-t0,1))
    out['psf']=dict(p=[float(v) for v in P.p],R=P.R,T=[[round(float(v),7) for v in z] for z in P.T],fw=fw,ps=ps,J=J.tolist(),gain=gain)
    r=20; a,b=int(round(x)),int(round(y)); cut=np.full((41,41),np.nan)
    for j in range(41):
        for i in range(41):
            if 0<=b-20+j<Hh and 0<=a-20+i<Ww: cut[j,i]=im[b-20+j,a-20+i]
    return out,cut

# written after a look at the cutouts and a two-source fit (one shape for the object, one widened shape for the neighbour), 24 December 2026
REJECT={'c4d_170912_023321':'blend: a wider source of similar or larger flux about 2 arcsec south, seeing 1.5 arcsec. The place moves by 0.57 arcsec (north) between a fit with the neighbour masked and a two-source fit',
 'c4d_170925_000239':'no clear point source: best S/N 4.6, 0.65 arcsec from the claimed place, width 1.5, on wide faint light with a detection 0.9 arcsec away'}
NOTES={'c4d_161006_000515':'another source 1.8 arcsec away (south-west), 1.5 times the flux of the object. A two-source fit moves the object by only 0.014 arcsec east, 0.015 north. This source is the reason for chi2 1.49. Rule R4 needs a look at deeper images',
 'c4d_211118_010444':'the 0.4 arcsec neighbour in the flags is the detection of the object itself: no other detection lies nearer. A two-source fit finds at most weak light 1.4 arcsec north, 0.3 of the flux (chi2 lower by 13 for 4 parameters); it moves the place by 0.01 arcsec'}
def main(a):
    if a[0]=='--join':
        C=json.load(open(a[1])); pos=[];no=[]; ho=[]
        for o in json.load(open(a[4])) if len(a)>4 else C.values():
            f=f"{a[2]}/{o['image']}.json"
            if not os.path.exists(f): no.append(dict(image=o['image'],reason='not in the Legacy viewer lists' if o['image'] in C and 'missing' in C[o['image']] else 'image not downloaded or code error')); continue
            r=json.load(open(f)); r.pop('psf',None); ho+=[dict(image=o['image'],**z) for z in r.get('holdout',[])]
            if 'fail' in r or r.get('sn',0)<4: no.append(dict(image=o['image'],reason=r.get('fail') or 'nothing with S/N 4 or more within 1.0 arcsec (best S/N %.1f)'%r['sn'],detail={k:v for k,v in r.items() if k!='holdout'})); continue
            if o['image'] in REJECT: no.append(dict(image=o['image'],reason=REJECT[o['image']],detail={k:v for k,v in r.items() if k!='holdout'})); continue
            r['note']=NOTES.get(o['image'],'')+('S/N under 5' if r['sn']<5 else ''); pos.append(r)
        e=np.array([[z['dE'],z['dN']] for z in ho]); p=np.array([[z['dE']/z['eE'],z['dN']/z['eN']] for z in ho]); J=dict(object='A24',written_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),method=' '.join(__doc__.split('Usage')[0].split())+' Errors: rms_ra (east, times cos Dec) and rms_dec are centroid error (larger of up to 160 artificial copies and the fit) and tie error added in squares; the 0.02 arcsec floor of mpc/RULES.md is NOT included. S/N uses the scatter of empty places near the source. Entries need S/N 4 here; the S/N 5 rule is not applied.',positions=pos,not_measured=no,holdout=dict(n=len(ho),median_e=round(float(np.median(e[:,0])),4),median_n=round(float(np.median(e[:,1])),4),mad_e=round(mad(e[:,0]),4),mad_n=round(mad(e[:,1]),4),pull_mad_e=round(mad(p[:,0]),2),pull_mad_n=round(mad(p[:,1]),2),stars=ho))
        json.dump(J,open(a[3]+'.tmp','w'),indent=1); os.replace(a[3]+'.tmp',a[3]); print(len(pos),'measured',len(no),'not'); return
    C=json.load(open(a[0])); os.makedirs(a[1],exist_ok=True)
    for k in a[2:] or list(C):
        f=f'{a[1]}/{k}.json'; o=C.get(k)
        if not o or 'missing' in o or (os.path.exists(f) and not a[2:]) : continue
        try: r,cut=measure(o)
        except Exception as e: import traceback; print(k,'ERROR',repr(e)[:200],traceback.format_exc()[-400:],flush=True); continue
        json.dump(r,open(f+'.t','w'),default=float); os.replace(f+'.t',f)
        if cut is not None: np.save(f[:-5]+'.npy',cut)
        print(k,{q:r.get(q) for q in('fail','band','sn','width_ratio','chi2','off_e','off_n','rms_ra','rms_dec','n_gaia','scatter_e','scatter_n','tie','edge_px','flags','noise_over_iv','shape_chi2','sec')},flush=True)
if __name__=='__main__': main(sys.argv[1:])
