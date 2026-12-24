"""Second, independent measurement of A11 in single exposures. Written from scratch; shares only the downloads (mpc/code/fetch.py) with code 1.
Star shape: elliptical Moffat plus a smoothed residual table (half-pixel grid) from isolated stars near the target.
Tie: Gaia DR3 (proper motion, parallax) -> plane polynomial of the residuals to the header solution, plus a BP-RP term (object BP-RP 1.2).
Usage: a11_measure.py [image ...]  -> partial results in $OUT, all in mpc/code2/A11.json. Status of every number: single exposures, no claim."""
import os,sys,json,time,warnings
os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np, sep
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.spatial import cKDTree
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'../code')); import fetch as F
OUT='/tmp/claude-0/-home-user-tess-moving-objects/9f1c2d28-8160-5fbe-9d25-ed8c7c040e80/scratchpad/c2_a11/'
SH=F.D+'../'; COL=1.2; OS=2; RT=14

class Psf:
    def __init__(s,p,T=None): s.p=p; s.T=T          # p=(a,b,theta,beta), table centred at (RT*OS)
    def __call__(s,dx,dy,w=1.):
        a,b,t,be=s.p; dx=dx/w; dy=dy/w; c,n=np.cos(t),np.sin(t); u=(dx*c+dy*n)/a; v=(-dx*n+dy*c)/b
        m=(be-1)/(np.pi*a*b)*(1+u*u+v*v)**-be
        if s.T is not None: m=m+map_coordinates(s.T,[dy*OS+RT*OS,dx*OS+RT*OS],order=3,mode='constant')
        return m/w**2
def cut(I,x,y,r):
    x0,y0=int(round(x)),int(round(y)); H,W=I['d'].shape
    ys=slice(max(0,y0-r),min(H,y0+r+1)); xs=slice(max(0,x0-r),min(W,x0+r+1)); yy,xx=np.mgrid[ys,xs]
    k=(np.hypot(xx-x,yy-y)<=r)
    return xx[k],yy[k],I['d'][ys,xs][k],I['v'][ys,xs][k],I['ok'][ys,xs][k]
def fit(I,P,x,y,r,width=False,data=None,maxmove=None):
    """x, y, flux, (width,) sky. Noise: 1/iv + model flux/gain, two passes."""
    xx,yy,d,v,ok=data if data is not None else cut(I,x,y,r)
    if ok.sum()<.7*len(ok) or ok.sum()<12: return None
    xx,yy,d,v=xx[ok],yy[ok],d[ok],v[ok]; q=[x,y]+([1.] if width else []); var=v; mm=maxmove or 3
    for _ in range(3):
        sg=np.sqrt(var)
        def lin(q):
            m=P(xx-q[0],yy-q[1],q[2] if width else 1.); A=np.stack([m,np.ones_like(m)],1)/sg[:,None]
            c,*_=np.linalg.lstsq(A,d/sg,rcond=None); return m,c
        def res(q): m,c=lin(q); return (c[0]*m+c[1]-d)/sg
        lo=[x-mm,y-mm]+([.3] if width else []); hi=[x+mm,y+mm]+([4.] if width else [])
        s=least_squares(res,np.clip(q,np.array(lo)+1e-6,np.array(hi)-1e-6),bounds=(lo,hi),x_scale=[.1,.1]+([.1] if width else []),diff_step=1e-4); q=s.x; m,c=lin(q); var=v+np.clip(c[0]*m,0,None)/I['g']
    e=.02; J=[c[0]*(P(xx-q[0]-(e if i==0 else 0),yy-q[1]-(e if i==1 else 0),q[2] if width else 1.)-m)/e for i in(0,1)]
    if width: J.append(c[0]*(P(xx-q[0],yy-q[1],q[2]+e)-m)/e)
    J+= [m,np.ones_like(m)]; J=np.stack(J,1)/sg[:,None]; C=np.linalg.pinv(J.T@J); n=len(d)-J.shape[1]
    er=np.sqrt(np.diag(C)); chi=float((s.fun**2).sum()/n); i=J.shape[1]-2
    core=np.hypot(xx-q[0],yy-q[1])<I.get('fw',4.)
    return dict(x=q[0],y=q[1],w=q[2] if width else 1.,ew=er[2] if width else 0,f=c[0],sky=c[1],ex=er[0],ey=er[1],ef=er[i],chi=chi,chic=float((s.fun[core]**2).mean()))
def load(e):
    p=[F.D+f"{e['id']}_{k}.fits" for k in('image','dq','iv')]
    if not all(map(os.path.exists,p)): p=F.ccd(e['lay'],e['id'])
    hd=fits.open(p[0]); d=hd[1].data.astype(float); h0,h1=hd[0].header,hd[1].header; q=fits.getdata(p[1]); iv=fits.getdata(p[2]).astype(float)
    ok=(q==0)&(iv>0)&np.isfinite(d); g=np.median(iv[ok]); ok&=iv>.2*g
    w=WCS(h1); ny,nx=d.shape
    c=w.all_pix2world([[nx/2,ny/2],[nx/2+1,ny/2],[nx/2,ny/2+1]],0); cd=np.cos(np.radians(c[0,1]))
    ps=float(np.mean([np.hypot((c[i,0]-c[0,0])*cd,c[i,1]-c[0,1])*3600 for i in(1,2)]))
    b=sep.Background(np.ascontiguousarray(d),mask=~ok,bw=128,bh=128); dd=d-b.back(); s0=np.median(1/iv[ok]); sky=b.globalback
    if sky<5*b.globalrms: sky=float(h0.get('AVSKY',h1.get('AVSKY',0)))
    rn=float(h1.get('RDNOISEA',h1.get('RDNOISE',h0.get('RDNOISE',6))))
    gain=(sky+np.sqrt(sky**2+4*s0*rn**2))/(2*s0)                       # from var = sky/g + (rn/g)^2
    # does iv describe the real pixel scatter?
    st=sep.extract(np.ascontiguousarray(dd),2.5,err=b.globalrms,mask=~ok,minarea=5,segmentation_map=True); em=ok&(st[1]==0)
    k=np.median(np.abs(dd[em]*np.sqrt(iv[em])))*1.4826
    I=dict(d=dd,v=np.where(ok,1/np.where(ok,iv,1),1e30)*k*k,ok=ok,q=q,g=gain,h0=h0,h1=h1,w=w,ps=ps,obj=st[0],noise_scale=float(k),empty=em)
    return I
def gaia(e,t):
    import csv
    R=[r for r in csv.DictReader(open(F.gaia(e['ra'],e['dec'])))]; f=lambda k:np.array([float(r[k]) if r[k] not in('','null') else np.nan for r in R])
    G={k:f(k) for k in('ra','dec','ra_error','dec_error','pmra','pmdec','pmra_error','pmdec_error','parallax','ruwe','phot_g_mean_mag','bp_rp')}; G['id']=np.array([r['source_id'] for r in R])
    dt=t.jyear-2016.; a,d=np.radians(G['ra']),np.radians(G['dec']); E=get_body_barycentric('earth',t).xyz.to('au').value
    px=np.nan_to_num(G['parallax']); px=np.where(px>0,px,0); pa=px*(E[0]*np.sin(a)-E[1]*np.cos(a)); pd=px*(E[0]*np.cos(a)*np.sin(d)+E[1]*np.sin(a)*np.sin(d)-E[2]*np.cos(d))
    G['r']=G['ra']+(np.nan_to_num(G['pmra'])*dt+pa)/3.6e6/np.cos(d); G['d']=G['dec']+(np.nan_to_num(G['pmdec'])*dt+pd)/3.6e6
    G['se']=np.hypot(G['ra_error'],np.nan_to_num(G['pmra_error'],nan=5)*dt)/1e3; G['sn']=np.hypot(G['dec_error'],np.nan_to_num(G['pmdec_error'],nan=5)*dt)/1e3
    return G
def tan(ra,de,r0,d0):
    a,d,d0=np.radians(np.asarray(ra)-r0),np.radians(de),np.radians(d0); c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a); k=np.degrees(1)*3600
    return np.cos(d)*np.sin(a)/c*k,(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a))/c*k
def untan(x,y,r0,d0):
    k=np.degrees(1)*3600; x,y=x/k,y/k; d0=np.radians(d0); D=np.cos(d0)-y*np.sin(d0)
    return r0+np.degrees(np.arctan2(x,D)),np.degrees(np.arctan2(np.sin(d0)+y*np.cos(d0),np.hypot(x,D)))
def basis(x,y,c,o,col,S=1000.):
    u,v=(x-c[0])/S,(y-c[1])/S; B=[u**i*v**(k-i) for k in range(o+1) for i in range(k+1)]
    if col is not None: B.append(col-COL)
    return np.stack(np.broadcast_arrays(*B),-1).astype(float)
class Tie:
    """residual (Gaia minus header) in arcsec as polynomial about the target, clipped, separately per axis"""
    def __init__(s,x,y,col,dE,dN,sE,sN,c,o,usecol,use=None):
        s.c,s.o,s.uc=c,o,usecol; B=basis(x,y,c,o,col if usecol else None); k=np.ones(len(x),bool) if use is None else use.copy(); k0=k.copy(); fl=.004
        for _ in range(12):
            r=[];s.p=[];s.C=[]
            for z,e in((dE,sE),(dN,sN)):
                w=1/np.hypot(e,fl); A=B[k]*w[k,None]; C=np.linalg.inv(A.T@A); p=C@(A.T@(z[k]*w[k])); q=z-B@p; r.append(q); s.p.append(p); s.C.append((C,w))
            sc=[1.4826*np.median(np.abs((q*cw[1])[k])) for q,cw in zip(r,s.C)]
            n=k0&(np.abs(r[0]*s.C[0][1])<3.5*max(sc[0],.5))&(np.abs(r[1]*s.C[1][1])<3.5*max(sc[1],.5))&(np.hypot(*r)<.3)
            if (n==k).all(): break
            k=n
        s.k=k; s.r=r; s.dof=k.sum()-B.shape[1]; s.chi=[float(((q*cw[1])[k]**2).sum()/max(s.dof,1)) for q,cw in zip(r,s.C)]; s.n=int(k.sum()); s.rms=[float(np.sqrt((q[k]**2).sum()/max(s.dof,1))) for q in r]
    def at(s,x,y,col=COL):
        b=basis(np.array([x]),np.array([y]),s.c,s.o,np.array([col]) if s.uc else None)[0]
        return [float(b@p) for p in s.p],[float(np.sqrt(b@C[0]@b*max(1,c))) for C,c in zip(s.C,s.chi)]
def measure(e,verbose=True):
    I=load(e); h0=I['h0']; h1=I['h1']; g=lambda k:h0.get(k,h1.get(k)); w=I['w']; ps=I['ps']; ny,nx=I['d'].shape; no=[]
    do=str(g('DATE-OBS')); do=do if 'T' in do else do+'T'+str(g('TIME-OBS') or g('UT')); t0=Time(do,scale='utc'); T=float(g('EXPTIME')); mid=t0+T/2/86400
    mo,me=g('MJD-OBS'),g('MJD-END'); tc=dict(date_obs=do,openshut=g('OPENSHUT'),obsid=g('OBSID'),start_minus_mjdobs=round((t0.mjd-float(mo))*86400,3) if mo else None,mid_minus_mean_mjd=round((mid.mjd-(float(mo)+float(me))/2)*86400,3) if mo and me else None,exptime=T)
    G=gaia(e,mid); ob=I['obj']; good=(ob['flag']==0)&(ob['npix']>6)
    # header offset: densest place of (Gaia - detection) differences
    r0,d0=e['ra'],e['dec']; gx,gy=w.all_world2pix(np.c_[G['r'],G['d']],0,quiet=True).T; k=(gx>-150)&(gx<nx+150)&(gy>-150)&(gy<ny+150)&(G['phot_g_mean_mag']<20.7)
    gi=np.where(k)[0]; br=np.argsort(-ob['flux'])[:len(gi)*2]; Tt=cKDTree(np.c_[ob['x'][br],ob['y'][br]]); R=40/ps; dl=[]
    for i in gi:
        for j in Tt.query_ball_point([gx[i],gy[i]],R): dl.append((gx[i]-ob['x'][br[j]],gy[i]-ob['y'][br[j]]))
    dl=np.array(dl); td=cKDTree(dl); cnt=np.array([len(z) for z in td.query_ball_point(dl,1.2/ps)]); a=np.argmax(cnt); off=dl[td.query_ball_point(dl[a],1.2/ps)].mean(0); no.append('header offset %.2f,%.2f px from %d pairs'%(off[0],off[1],cnt[a]))
    # rough linear map Gaia-pixel -> image pixel
    X,Y=gx-off[0],gy-off[1]; ta=cKDTree(np.c_[ob['x'],ob['y']])
    for tol in(1.5,.8,.6):
        dd,j=ta.query(np.c_[np.nan_to_num(X,nan=-1e9),np.nan_to_num(Y,nan=-1e9)]); m=np.where(k&(dd<tol/ps))[0]; A=np.c_[np.ones(len(m)),gx[m],gy[m]]
        cx,cy=[np.linalg.lstsq(A,ob[c][j[m]],rcond=None)[0] for c in('x','y')]; r=np.hypot(A@cx-ob['x'][j[m]],A@cy-ob['y'][j[m]]); q=r<max(3*np.median(r),.3); cx,cy=[np.linalg.lstsq(A[q],ob[c][j[m]][q],rcond=None)[0] for c in('x','y')]
        lin=lambda u,v:(cx[0]+cx[1]*u+cx[2]*v,cy[0]+cy[1]*u+cy[2]*v); X,Y=lin(gx,gy)
    ux,uy=w.all_world2pix([[r0,d0]],0,quiet=True)[0]; tx,ty=lin(ux,uy)
    # stars: isolated in Gaia and in the detections, off the edge, not masked
    m=np.where(k&(X>20)&(X<nx-21)&(Y>20)&(Y<ny-21))[0]
    tg=cKDTree(np.c_[X[gi],Y[gi]]); dn=np.array([tg.query([X[i],Y[i]],2)[0][1] for i in m]); d1,j1=ta.query(np.c_[X[m],Y[m]]); c2=ta.query(np.c_[X[m],Y[m]],2); f1=ob['flux'][j1]
    nb=np.array([sum(ob['flux'][q] for q in ta.query_ball_point([X[i],Y[i]],4.5/ps) if q!=j) for i,j in zip(m,j1)])
    iso=(dn>4.5/ps)&(nb<.02*f1)&(d1<1./ps); m,j1=m[iso],j1[iso]; pk=ob['cpeak'][j1]; sat=float(h1.get('SATURATE',h0.get('SATURATE',45000)))
    lim=ob['peak'][j1]<.5*sat; m,j1=m[lim],j1[lim]; sn=ob['flux'][j1]/np.sqrt(ob['npix'][j1]*np.median(I['v'][I['ok']]))
    # star shape, stars nearest to the target
    c=np.where((sn>60)&(ob['flag'][j1]==0)&(G['ruwe'][m]<1.4))[0]; c=c[np.argsort(np.hypot(ob['x'][j1[c]]-tx,ob['y'][j1[c]]-ty))][:45]
    if len(c)<8: c=np.where((sn>25)&(ob['flag'][j1]==0))[0]; c=c[np.argsort(np.hypot(ob['x'][j1[c]]-tx,ob['y'][j1[c]]-ty))][:45]; no.append('few stars for shape')
    if verbose: print(e['image'],'ps %.4f gain %.2f noise %.3f'%(ps,I['g'],I['noise_scale']),no[0],'target xy %.1f %.1f'%(tx,ty),'iso',len(m),'shape stars',len(c),flush=True)
    def one(i):
        dat=cut(I,ob['x'][j1[i]],ob['y'][j1[i]],RT-2); xx,yy,d,v,ok=dat; F0=ob['flux'][j1[i]]; s=np.sqrt(v+np.clip(d,0,None)/I['g']+(.02*np.clip(d,0,None))**2)
        f=lambda p:((lambda M:(p[2]*M+p[3]-d/F0)[ok]*F0/s[ok])(Psf((abs(p[4]),abs(p[5]),p[6],p[7]))(xx-p[0],yy-p[1])))
        q=least_squares(f,[ob['x'][j1[i]],ob['y'][j1[i]],1.1,0,2.5,2.4,.3,3.],x_scale=[.1,.1,.1,.001,.3,.3,.3,.5]).x
        a,b,t=abs(q[4]),abs(q[5]),q[6]
        if a<b: a,b,t=b,a,t+np.pi/2
        return a,b,t%np.pi,q[7],2*np.sqrt(a*b)*np.sqrt(2**(1/q[7])-1)
    M=np.array([one(i) for i in c]); fw=np.median(M[:,4]); u=np.abs(M[:,4]-fw)<3*max(1.4826*np.median(np.abs(M[:,4]-fw)),.05); c,M=c[u],M[u]; be=np.median(np.clip(M[:,3],1.5,8))
    q=M[:,0]**2-M[:,1]**2; t=.5*np.arctan2(np.median(q*np.sin(2*M[:,2])),np.median(q*np.cos(2*M[:,2]))); a=np.median(M[:,0]); b=np.median(M[:,1]); I['fw']=fw=float(np.median(M[:,4])); P=Psf((a,b,t,be)); r=max(6,min(RT-2,int(round(2.0*fw))))
    for it in range(5):
        N=RT*OS; num=np.zeros((2*N+1,)*2); den=num.copy(); gy_,gx_=np.mgrid[-N:N+1,-N:N+1]/OS; ch=[]
        for i in c:
            dat=cut(I,ob['x'][j1[i]],ob['y'][j1[i]],RT-1); s=fit(I,P,ob['x'][j1[i]],ob['y'][j1[i]],r,data=dat)
            if s is None: continue
            ch.append(s['chi']); xx,yy,d,v,ok=[z[dat[4]] for z in dat]; dx,dy=xx-s['x'],yy-s['y']; z=(d-s['sky'])/s['f']-P(dx,dy); wt=s['f']**2/(v+np.clip(s['f']*P(dx,dy),0,None)/I['g']+(.01*s['f']*P(dx,dy))**2)
            su=np.abs(z)*np.sqrt(wt)<8+0*z; a_,b_=np.round(dy*OS).astype(int)+N,np.round(dx*OS).astype(int)+N; g2=su&(a_>=0)&(a_<=2*N)&(b_>=0)&(b_<=2*N); np.add.at(num,(a_[g2],b_[g2]),(z*wt)[g2]); np.add.at(den,(a_[g2],b_[g2]),wt[g2])
        S=.8; D=gaussian_filter(den,S)+1e-9; T=gaussian_filter(num,S)/(D+.02*np.median(D[N-4:N+5,N-4:N+5])); T*=np.clip((RT-1.-np.hypot(gx_,gy_))/2,0,1)
        T0=T if P.T is None else P.T+T; cx0=[(T0*z).sum()/OS**2 for z in(gx_,gy_)]; P=Psf((a,b,t,be),T0)
    r=max(5,int(round(1.8*fw)))
    # all Gaia stars
    L=[]
    for i,j in zip(m,j1):
        if sn[np.where(m==i)[0][0]]<12: continue
        s=fit(I,P,ob['x'][j],ob['y'][j],r); qq=I['q'][max(0,int(s['y'])-3):int(s['y'])+4,max(0,int(s['x'])-3):int(s['x'])+4].any() if s else True
        if s is None or qq or s['chic']>8+(s['f']/s['ef']/60)**2: continue
        L.append((i,s))
    gi=np.array([i for i,_ in L]); sx,sy,ex,ey,ff,fe=[np.array([s[z] for _,s in L]) for z in('x','y','ex','ey','f','ef')]
    ra1,de1=w.all_pix2world(np.c_[sx,sy],0).T; hE,hN=tan(ra1,de1,r0,d0); gE,gN=tan(G['r'][gi],G['d'][gi],r0,d0); dE,dN=gE-hE,gN-hN
    col=G['bp_rp'][gi]; use=np.isfinite(col)&(G['ruwe'][gi]<1.4)&np.isfinite(G['pmra'][gi]); col=np.where(np.isfinite(col),col,COL)
    # pixel axes on the sky (for errors)
    jac=lambda x,y:(lambda c:np.array([[(c[1,0]-c[0,0])*np.cos(np.radians(d0)),(c[2,0]-c[0,0])*np.cos(np.radians(d0))],[c[1,1]-c[0,1],c[2,1]-c[0,1]]])*3600)(w.all_pix2world([[x,y],[x+1,y],[x,y+1]],0))
    Jt=jac(tx,ty); sE=np.hypot(np.hypot(Jt[0,0]*ex,Jt[0,1]*ey),G['se'][gi]); sN=np.hypot(np.hypot(Jt[1,0]*ex,Jt[1,1]*ey),G['sn'][gi])
    n=use.sum(); o=3 if n>=70 else 2 if n>=25 else 1; uc=n>=20; no.append(f'tie order {o}, color term {"yes" if uc else "no"}')
    tie=lambda use,o=o,uc=uc:Tie(sx,sy,col,dE,dN,sE,sN,(tx,ty),o,uc,use); K=tie(use)
    def sky(K,x,y,c=COL):
        a,b=w.all_pix2world([[x,y]],0)[0]; E,N=tan(a,b,r0,d0); z,er=K.at(x,y,c); return E+z[0],N+z[1],er
    # claimed place under the final tie -> pixel
    px,py=tx,ty
    for _ in range(6): E,N,_e=sky(K,px,py); dp=np.linalg.solve(Jt,[E,N]); px-=dp[0]; py-=dp[1]
    edge=float(min(px,py,nx-1-px,ny-1-py))
    # scan starts inside 1 arcsec; best = highest S/N, nearest named too
    c=[]; h=1./ps
    for ax in np.arange(-h,h+.1,1.):
        for ay in np.arange(-h,h+.1,1.):
            if np.hypot(ax,ay)>h: continue
            s=fit(I,P,px+ax,py+ay,r,maxmove=1.5)
            if s and s['f']>0 and np.hypot(s['x']-px,s['y']-py)<=h*1.05 and max(abs(s['x']-px-ax),abs(s['y']-py-ay))<1.49: c.append(s)
    base=dict(image=e['image'],expnum=e['expnum'],ccd=e['ccd'],band=e['filt'],utc_mid=mid.isot[:23],time_check=tc,claimed_xy=[round(px,2),round(py,2)],edge_px=round(edge,1),fwhm_arcsec=round(fw*ps,3),n_shape=len(M),n_gaia=K.n,scatter_e=round(K.rms[0],4),scatter_n=round(K.rms[1],4),tie_chi2=[round(z,2) for z in K.chi],color_term=[round(float(p[-1]),4) for p in K.p] if uc else None,pixscale=round(ps,4))
    if not c: return dict(base,reason='no fit within 1 arcsec (masked or outside the chip)',note='; '.join(no))
    s=max(c,key=lambda s:s['f']/s['ef']); s=fit(I,P,s['x'],s['y'],r,maxmove=1.); W=fit(I,P,s['x'],s['y'],r,True,maxmove=1.)
    others=sorted({(round((q['x']-px)*ps,1),round((q['y']-py)*ps,1),round(q['f']/q['ef'],1)) for q in c if np.hypot(q['x']-s['x'],q['y']-s['y'])>1.5},key=lambda z:-z[2])[:2]
    # artificial copies in empty places
    rg=np.random.default_rng(11); tk=[]; em=I['empty']; tr=0; R=int(1.5*fw)
    while len(tk)<250 and tr<20000:
        tr+=1; x=rg.uniform(max(20,px-700),min(nx-21,px+700)); y=rg.uniform(max(20,py-700),min(ny-21,py+700)); xi,yi=int(x),int(y)
        if not em[yi-R:yi+R+1,xi-R:xi+R+1].all(): continue
        xx,yy,d,v,ok=cut(I,x,y,r); M_=s['f']*P(xx-x,yy-y); dat=(xx,yy,d+M_+rg.normal(size=len(d))*np.sqrt(np.clip(M_,0,None)/I['g']),v,ok)
        q=fit(I,P,x+rg.normal()*.3,y+rg.normal()*.3,r,data=dat,maxmove=1./ps); q0=np.linalg.lstsq(np.c_[P(xx-x,yy-y),np.ones(len(d))],d,rcond=None)[0][0]
        if q: tk.append((q['x']-x,q['y']-y,q['f']/s['f'],q0,q['chi']))
    tk=np.array(tk); rob=lambda z:1.4826*np.median(np.abs(z-np.median(z))); cx_,cy_,cf=[max(rob(tk[:,i]),min(np.std(tk[:,i]),1.5*rob(tk[:,i]))) for i in(0,1,3)]
    sc=max(1,np.sqrt(s['chi'])); px_e=max(cx_,s['ex']*sc),max(cy_,s['ey']*sc); E,N,te=sky(K,s['x'],s['y']); ra,de=untan(E,N,r0,d0)
    cE,cN=np.hypot(Jt[0,0]*px_e[0],Jt[0,1]*px_e[1]),np.hypot(Jt[1,0]*px_e[0],Jt[1,1]*px_e[1]); sn_=s['f']/max(s['ef']*sc,cf)
    yy,xx=np.mgrid[0:ny,0:nx][:, max(0,int(s['y'])-12):int(s['y'])+13, max(0,int(s['x'])-12):int(s['x'])+13]; rr=np.hypot(xx-s['x'],yy-s['y']); bad=(I['q'][yy,xx]!=0)|~I['ok'][yy,xx]; fl=dict(n_flagged_within_1_fwhm=int((bad&(rr<fw)).sum()),n_flagged_within_2_fwhm=int((bad&(rr<2*fw)).sum()),dq_values=sorted(int(z) for z in set(I['q'][yy,xx][rr<2*fw]) if z))
    # other solutions: tie order and color term, and near stars only
    alt={}
    for nm,(oo,cc,us) in dict(order1=(1,uc,use),order2=(2,uc,use),order3=(3,uc,use),no_color=(o,False,use),near_900px_order1=(1,uc and (use&(np.hypot(sx-px,sy-py)<900)).sum()>15,use&(np.hypot(sx-px,sy-py)<900))).items():
        try: k1=tie(us,oo,cc); z=sky(k1,s['x'],s['y']); alt[nm]=[round(z[0]-E,4),round(z[1]-N,4),k1.n]
        except Exception: pass
    # hold-out: each tie star left out in turn; two faint ones nearest in brightness named
    ho=[]
    for z in np.where(K.k)[0]:
        u=use.copy(); u[z]=False; k1=tie(u); a_=k1.at(sx[z],sy[z],col[z])[0]; ho.append((z,dE[z]-a_[0],dN[z]-a_[1]))
    z=np.array(ho); zi=z[:,0].astype(int); snr=ff[zi]/fe[zi]; fa=np.argsort(np.abs(np.log(snr/sn_)))[:max(6,len(z)//5)]; nm=[]
    for q in fa[:2]: i=zi[q]; nm.append(dict(gaia_id=G['id'][gi[i]],G=round(float(G['phot_g_mean_mag'][gi[i]]),2),sn=round(float(snr[q]),1),dE=round(z[q,1],4),dN=round(z[q,2],4),expected=[round(float(sE[i]),4),round(float(sN[i]),4)]))
    rr_=lambda v:round(float(np.sqrt(np.mean(v**2))),4)
    # bright stars dimmed to the target's flux and put into empty places nearby is what the copies do; bias of copies:
    out=dict(base,ra_deg=round(ra,7),dec_deg=round(de,7),rms_ra=round(float(np.hypot(cE,te[0])),4),rms_dec=round(float(np.hypot(cN,te[1])),4),centroid_e=round(float(cE),4),centroid_n=round(float(cN),4),tie_e=round(te[0],4),tie_n=round(te[1],4),sn=round(sn_,2),sn_formal=round(s['f']/s['ef'],2),width_ratio=round(W['w'],3) if W else None,width_err=round(W['ew'],3) if W else None,chi2=round(s['chi'],3),chi2_core=round(s['chic'],3),xy=[round(s['x'],3),round(s['y'],3)],flux=round(s['f'],1),minus_claimed=[round(E,3),round(N,3)],other_peaks_dx_dy_sn=others,
      flags='none' if not fl['n_flagged_within_1_fwhm'] else 'flagged pixels within 1 fwhm',flag_detail=fl,copies=dict(n=len(tk),bias_px=[round(float(np.median(tk[:,i])),3) for i in(0,1)],flux_ratio=round(float(np.median(tk[:,2])),3)),alt_tie_minus_used=alt,
      holdout=dict(all_n=len(z),all_rms=[rr_(z[:,1]),rr_(z[:,2])],faint_n=len(fa),faint_rms=[rr_(z[fa,1]),rr_(z[fa,2])],faint_expected=[rr_(sE[zi[fa]]),rr_(sN[zi[fa]])],stars=nm))
    try:
        z=e['image'].split('_'); nt=(Time(f'20{z[1][:2]}-{z[1][2:4]}-{z[1][4:]}T{z[2][:2]}:{z[2][2:4]}:{z[2][4:6]}').mjd-t0.mjd)*86400
        if abs(nt)>2: no.append('the time in the file name is %.0f s later than DATE-OBS; DATE-OBS used (see time_check)'%nt)
    except Exception: pass
    if edge<20: no.append('less than 20 px from the edge')
    elif edge<35: no.append('near the chip edge, where the pixel grid is distorted; not modelled')
    out['note']='; '.join(no); out['_diag']=dict(sx=sx.tolist(),sy=sy.tolist(),rE=K.r[0].tolist(),rN=K.r[1].tolist(),k=K.k.tolist(),sn=(ff/fe).tolist(),col=col.tolist())
    yi,xi=int(round(s['y'])),int(round(s['x'])); st=np.full((2,41,41),np.nan); ys,xs=np.mgrid[yi-20:yi+21,xi-20:xi+21]; q=(ys>=0)&(ys<ny)&(xs>=0)&(xs<nx); st[0][q]=I['d'][ys[q],xs[q]]; st[1][q]=st[0][q]-s['sky']-s['f']*P(xs[q]-s['x'],ys[q]-s['y']); np.savez(OUT+e['image']+'.npz',st=st,sig=np.sqrt(np.median(I['v'][I['ok']])),psf=P.T)
    return out
METHOD='Own code (a11_measure.py). Star shape: elliptical Moffat plus smoothed residual table on a half-pixel grid, up to 45 isolated stars nearest to the target. Fit of x, y, flux, sky with weights from iv (scaled to the real scatter of empty pixels) and mask. Tie: Gaia DR3 with proper motion and parallax, polynomial of the residuals to the header solution (order by star count), BP-RP term, object taken as BP-RP 1.2. rms = centroid error (larger of 250 artificial copies and fit) and tie error, added in squares; NO floor added. S/N uses the larger of the scaled fit error and the scatter in empty places.'
def tasks():
    L=[dict(o) for o in json.load(open(SH+'claimed.json'))['A11']]
    f=SH+'a11_added.json'
    if os.path.exists(f):
        J=json.load(open(f)); J=J if isinstance(J,list) else J.get('A11') or J.get('added') or J.get('exposures') or []
        L+=[dict(o,added=True) for o in J if o.get('image') not in {x['image'] for x in L}]
    return L
def main():
    os.makedirs(OUT,exist_ok=True); T=tasks(); pick=sys.argv[1:]
    for o in T:
        if pick and o['image'] not in pick: continue
        f=OUT+'r_'+o['image']+'.json'
        try:
            if 'lay' not in o or 'id' not in o:
                m=[e for e in F.list_exposures(o['ra'],o['dec']) if e['name']==o['image']]
                if not m: raise RuntimeError('not in the exposure list of the Legacy viewer at the claimed place')
                o={**m[0],**o}
            t=time.time(); r=measure(o); r['added']=bool(o.get('added')); print({k:v for k,v in r.items() if k!='_diag'},'%.0f s'%(time.time()-t),flush=True)
        except Exception as x:
            import traceback; traceback.print_exc(); r=dict(image=o['image'],reason=repr(x)[:300])
        json.dump(r,open(f+'.t','w')); os.replace(f+'.t',f)
    pos,nm=[],[]
    for o in T:
        f=OUT+'r_'+o['image']+'.json'
        if not os.path.exists(f): nm.append(dict(image=o['image'],reason='not run yet')); continue
        r=json.load(open(f)); r.pop('_diag',None); (nm if 'reason' in r else pos).append(r)
    J=dict(object='A11',written_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),status='second code, single exposures; nothing was sent to anyone',method=METHOD,positions=pos,not_measured=nm,holdout={r['image']:r['holdout'] for r in pos})
    f=HERE+'/A11.json'; json.dump(J,open(f+'.t','w'),indent=1); os.replace(f+'.t',f)
if __name__=='__main__': main()
