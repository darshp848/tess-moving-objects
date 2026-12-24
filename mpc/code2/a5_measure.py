"""Second, independent code for the DECam positions of A5. Written from the brief only, without reading the first code or its results.
Star shape: one elliptical Moffat for the chip region plus a 1-pixel residual table from isolated Gaia stars.
Fit: x, y, flux, sky with inverse variance (plus photon noise of the source) and mask; neighbors fitted together.
Tie: Gaia DR3 moved to the date, polynomial correction to the header solution plus a color term (object taken as BP-RP 1.2).
Usage: a5_measure.py jobs.json outdir out.json   (jobs: list of image, id, ra, dec, gaia, filt, expnum, ccd)"""
import os; os.environ['OMP_NUM_THREADS']='1'
import sys,json,time,warnings,csv,datetime
import numpy as np, sep
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
from astropy.table import Table
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.spatial import cKDTree
warnings.filterwarnings('ignore'); sep.set_extract_pixstack(3000000)
IMG='/tmp/claude-0/-home-user-tess-moving-objects/9f1c2d28-8160-5fbe-9d25-ed8c7c040e80/scratchpad/shared/img/'
mad=lambda a:1.4826*np.median(np.abs(a-np.median(a)))
GAIN=4.                                         # electrons per image unit
H=14                                            # half size of the residual table in pixels

class PSF:
    def __init__(s,p): s.p=p; s.T=np.zeros((2*H+1,2*H+1)); s.norm=1.
    def moff(s,u,v):
        a,b,c,be=s.p; return (1+a*u*u+b*v*v+c*u*v)**(-be)*(be-1)/np.pi*np.sqrt(max(a*b-c*c/4,1e-9))
    def __call__(s,u,v,st=1.):
        u=u/st; v=v/st
        return (s.moff(u,v)+map_coordinates(s.T,[v+H,u+H],order=3,mode='constant'))/s.norm/st**2
    def fwhm(s):
        a,b,c,be=s.p; k=2**(1/be)-1; return 2*np.sqrt(k)/(a*b-c*c/4)**.25

def fit(D,V,B,P,x,y,R,G=None,st=None,nb=(),freest=False,maxmove=4.):
    """Gauss-Newton fit; nb: neighbors (x,y) fitted together. Returns dict or None."""
    G=G or GAIN; x0,y0=x,y; n=1+len(nb); pos=np.array([[x,y]]+[list(q) for q in nb],float); sc=1. if st is None else st; F=None
    ix,iy=int(round(x)),int(round(y)); r=int(np.ceil(R))
    if ix-r<0 or iy-r<0 or ix+r>=D.shape[1] or iy+r>=D.shape[0]:
        if not(0<=ix<D.shape[1] and 0<=iy<D.shape[0]): return None
    Y,X=np.mgrid[max(iy-r,0):min(iy+r+1,D.shape[0]),max(ix-r,0):min(ix+r+1,D.shape[1])]
    g=(np.hypot(X-x,Y-y)<=R)&~B[Y,X]&(V[Y,X]>0)
    if g.sum()<30: return None
    X=X[g].astype(float);Y=Y[g].astype(float);d=D[Y.astype(int),X.astype(int)];v=V[Y.astype(int),X.astype(int)]; m=np.zeros_like(d); h=.05
    for it in range(25):
        A=[np.ones_like(d)]; w=1/np.sqrt(v+np.clip(m,0,None)/G)
        for q in pos: A.append(P(X-q[0],Y-q[1],sc))
        if F is None:
            F=np.linalg.lstsq((np.array(A)*w).T,d*w,rcond=None)[0]; m=F[1:]@np.array(A[1:]); continue
        J=list(A)
        for k,q in enumerate(pos):
            f=max(F[k+1],1e-3); J.append(-f*(P(X-q[0]+h,Y-q[1],sc)-P(X-q[0]-h,Y-q[1],sc))/(2*h)); J.append(-f*(P(X-q[0],Y-q[1]+h,sc)-P(X-q[0],Y-q[1]-h,sc))/(2*h))
        if freest: J.append(F[1]*(P(X-pos[0,0],Y-pos[0,1],sc+.02)-P(X-pos[0,0],Y-pos[0,1],sc-.02))/.04)
        J=np.array(J); res=d-F@np.array(A)
        N=(J*w**2)@J.T; 
        try: C=np.linalg.inv(N+np.diag(np.diag(N))*1e-9)
        except np.linalg.LinAlgError: return None
        p=C@((J*w**2)@res); F=F+p[:n+1]; dp=np.clip(p[n+1:n+1+2*n].reshape(n,2),-1,1); pos=pos+dp
        if freest: sc=float(np.clip(sc+np.clip(p[-1],-.2,.2),.3,3))
        if np.hypot(pos[0,0]-x0,pos[0,1]-y0)>maxmove: return None
        m=F[1:]@np.array([P(X-q[0],Y-q[1],sc) for q in pos])
        if it>2 and np.abs(dp[0]).max()<1e-4: break
    chi=float((((d-F[0]-m)*w)**2).sum()/(len(d)-len(J)))
    return dict(x=pos[0,0],y=pos[0,1],flux=F[1],sky=F[0],ex=np.sqrt(C[n+1,n+1]),ey=np.sqrt(C[n+2,n+2]),ef=np.sqrt(C[1,1]),chi2=chi,st=sc,est=np.sqrt(C[-1,-1]) if freest else None,npix=len(d),nbflux=[float(z) for z in F[2:]],nbpos=pos[1:].tolist())

def build_psf(D,V,B,sx,sy,fw):
    p=np.array([1/(fw*.75)**2*1.2,1/(fw*.75)**2*1.2,0.,3.]); al=[]
    for x,y in zip(sx,sy):                     # Moffat by star, then the median
        ix,iy=int(round(x)),int(round(y)); r=H-2; Y,X=np.mgrid[iy-r:iy+r+1,ix-r:ix+r+1]; d=D[iy-r:iy+r+1,ix-r:ix+r+1]; g=~B[iy-r:iy+r+1,ix-r:ix+r+1]; w=1/np.sqrt(V[iy-r:iy+r+1,ix-r:ix+r+1]+np.clip(d,0,None)/GAIN); g&=np.isfinite(w)
        def f(q):
            u,v=X-q[0],Y-q[1]; z=1+q[4]*u*u+q[5]*v*v+q[6]*u*v
            return ((q[2]*np.clip(z,1e-3,None)**(-q[7])+q[3]-d)*w)[g]
        try: s=least_squares(f,[x,y,d.max(),0,*p],x_scale=[1,1,d.max(),1,.05,.05,.02,1],max_nfev=60)
        except Exception: continue
        if s.success and 1.3<s.x[7]<12: al.append(s.x[4:])
    P=PSF(np.median(al,axis=0)); T0=None
    for it in range(4):                        # residual table on the common center, repeated
        W=[]
        for x,y in zip(sx,sy):
            q=fit(D,V,B,P,x,y,H-3)
            if q is None or q['flux']<=0: continue
            ix,iy=int(round(q['x'])),int(round(q['y'])); r=H+3
            if ix-r<0 or iy-r<0 or ix+r>=D.shape[1] or iy+r>=D.shape[0]: continue
            Y,X=np.mgrid[iy-r:iy+r+1,ix-r:ix+r+1]; c=(D[iy-r:iy+r+1,ix-r:ix+r+1]-q['sky'])/q['flux']-P.moff(X-q['x'],Y-q['y'])/P.norm; bad=B[iy-r:iy+r+1,ix-r:ix+r+1]; c=np.where(bad,0,c)
            gy,gx=np.mgrid[-H:H+1,-H:H+1]; t=map_coordinates(c,[gy+q['y']-iy+r,gx+q['x']-ix+r],order=3); b=map_coordinates(bad.astype(float),[gy+q['y']-iy+r,gx+q['x']-ix+r],order=1)>.05; t[b]=np.nan; W.append(t)
        T=np.nan_to_num(np.nanmedian(W,axis=0)); gy,gx=np.mgrid[-H:H+1,-H:H+1]; rr=np.hypot(gx,gy); T-=np.median(T[rr>H-2]); T=np.where(rr>7,gaussian_filter(T,1),T)*np.clip((H-rr)/2,0,1); P.T=T*P.norm
        yy,xx=np.mgrid[-40:41,-40:41]; P.norm=1.; P.norm=float(P(xx.astype(float),yy.astype(float)).sum())
    return P,len(W)

def tie(g,wx,wy,ix,iy,ord,seed=None):
    """robust polynomial fit of Gaia minus header place (arcsec), with color; returns function values and errors at the object"""
    X=(g['x']-ix)/1000;Y=(g['y']-iy)/1000;c=g['col']-1.2
    T=[np.ones_like(X),X,Y]+([X*X,X*Y,Y*Y] if ord>1 else [])+([X**3,X*X*Y,X*Y*Y,Y**3] if ord>2 else [])+[c]; A=np.array(T).T
    s=np.hypot(g['ec'],.012); ok=np.ones(len(X),bool)
    for it in range(15):
        o=[]
        for r in (g['de'],g['dn']):
            w=1/s; C=np.linalg.inv((A[ok]*w[ok,None]**2).T@A[ok]); b=C@((A[ok]*w[ok,None]**2).T@r[ok]); o.append((b,C,r-A@b))
        z=np.max([np.abs(o[k][2])/np.hypot(s,mad(o[k][2][ok])*.5) for k in(0,1)],axis=0); lim=np.max([3*mad(o[k][2][ok]) for k in(0,1)])
        n=(np.hypot(o[0][2],o[1][2])<max(1.5*lim,.03))&(z<4)
        if (n==ok).all(): break
        ok=n
    R=[]
    for b,C,r in o:
        chi=np.sum((r[ok]/s[ok])**2)/(ok.sum()-len(b)); R.append(dict(off=b[0],err=np.sqrt(C[0,0]*max(chi,1)),scat=float(np.std(r[ok])),color=b[-1],ecolor=np.sqrt(C[-1,-1]*max(chi,1)),b=b))
    return R,ok,A

def measure(j,out):
    global GAIN
    GAIN=float(j.get('gain',4.)); t0=time.time(); f=j.get('files') or [IMG+f"{j['id']}_{k}.fits" for k in('image','dq','iv')]
    h=fits.open(f[0]); e=[k for k in range(len(h)) if h[k].data is not None][0]; ph=h[0].header; eh=h[e].header; g0=lambda k:ph.get(k,eh.get(k))
    I=h[e].data.astype(np.float64); dq=[k.data for k in fits.open(f[1]) if k.data is not None][0]; iv=[k.data for k in fits.open(f[2]) if k.data is not None][0].astype(float)
    B=(dq!=0)|(iv<=0)|~np.isfinite(I); I=np.where(np.isfinite(I),I,0); bk=sep.Background(I.copy(order='C'),mask=B,bw=64,bh=64); D=I-bk.back(); V=np.where(iv>0,1/np.where(iv>0,iv,1),0)
    emp=np.where(B,np.nan,D*np.sqrt(np.clip(iv,0,None))); q=emp[::3,::3]; q=q[np.isfinite(q)]; q=q[np.abs(q)<3]; noise=mad(q); V*=max(noise,.5)**2      # weights to the real pixel scatter
    ob=sep.extract(D.copy(order='C'),1.5,err=np.sqrt(np.where(B,1e6,V)),mask=B,minarea=5); W=WCS(eh)
    dobs=Time(g0('DATE-OBS'),scale='utc'); ex=float(g0('EXPTIME')); mid=dobs+ex/2/86400; m2=(g0('MJD-OBS')+(g0('MJD-END') or np.nan))/2; dt=(m2-mid.mjd)*86400; ds=(g0('MJD-OBS')-dobs.mjd)*86400
    G=Table.read(j['gaia'],format='ascii.csv'); yr=mid.jyear-2016.; cosd=np.cos(np.radians(np.array(G['dec'])))
    fl=lambda k:np.ma.filled(np.ma.asarray(G[k]).astype(float),np.nan)
    pr,pd=np.nan_to_num(fl('pmra')),np.nan_to_num(fl('pmdec')); gr=fl('ra')+pr*yr/3.6e6/cosd; gd=fl('dec')+pd*yr/3.6e6; gm=fl('phot_g_mean_mag'); gc=fl('bp_rp'); ru=fl('ruwe'); per=np.hypot(fl('pmra_error'),fl('pmdec_error'))*abs(yr)/1e3
    px,py=W.all_world2pix(gr,gd,0,quiet=True); NY,NX=D.shape; on=(px>12)&(px<NX-13)&(py>12)&(py<NY-13)
    # first shift from bright detections
    tr=cKDTree(np.c_[ob['x'],ob['y']]); b=on&(gm<18.5)&(gm>14.5); dd,ii=tr.query(np.c_[px[b],py[b]],distance_upper_bound=8); k=np.isfinite(dd); sh=[np.median(ob['x'][ii[k]]-px[b][k]),np.median(ob['y'][ii[k]]-py[b][k])]; big=np.zeros(2); lin=None
    if j.get('files'):                         # rough header solution: offset from the pair histogram, then a linear map
        b=(gm<18.5)&(gm>14)&(px>-300)&(px<NX+300)&(py>-300)&(py<NY+300); br_=np.argsort(-ob['flux'])[:1500]; dX=(ob['x'][br_][:,None]-px[b][None]).ravel(); dY=(ob['y'][br_][:,None]-py[b][None]).ravel(); hh_,xe,ye=np.histogram2d(dX,dY,bins=np.arange(-300,301,4)); hs=gaussian_filter(hh_,.8); kx,ky=np.unravel_index(hs.argmax(),hs.shape); n_peak=[int(hh_[kx-1:kx+2,ky-1:ky+2].sum()),float(np.median(hh_)*9)]
        A_=lambda x,y:np.c_[np.ones_like(x),x/1000,y/1000]; lin=np.zeros((3,2)); lin[0]=[xe[kx]+2,ye[ky]+2]
        for lim in (8,5,3,2,2):
            u_=px+(A_(px,py)@lin)[:,0]; v_=py+(A_(px,py)@lin)[:,1]; dd,ii=tr.query(np.c_[u_[b],v_[b]],distance_upper_bound=lim); k=np.isfinite(dd); lin=np.linalg.lstsq(A_(px[b][k],py[b][k]),np.c_[ob['x'][ii[k]]-px[b][k],ob['y'][ii[k]]-py[b][k]],rcond=None)[0]
        print('start map',j['image'],n_peak,int(k.sum()),lin.round(3).tolist(),flush=True); hx,hy=px,py; u_=A_(hx,hy)@lin; px=hx+u_[:,0]; py=hy+u_[:,1]; on=(px>12)&(px<NX-13)&(py>12)&(py<NY-13); sh=list(lin[0])
    else: px=px+sh[0]; py=py+sh[1]
    tg=cKDTree(np.c_[px,py]); mag=gm
    def isolated(a,rad,dm):
        n=[q for q in tg.query_ball_point([px[a],py[a]],rad) if q!=a]; return all(mag[q]>mag[a]+dm for q in n)
    ox,oy=[float(q) for q in W.all_world2pix(j['ra'],j['dec'],0,quiet=True)]; 
    if lin is None: ox+=sh[0];oy+=sh[1]
    else: u_=A_(np.array([ox]),np.array([oy]))@lin; ox+=float(u_[0,0]); oy+=float(u_[0,1])
    n=dict(image=j['image'],expnum=j['expnum'],ccd=j['ccd'],band=j['filt'])
    fwp=float(eh.get('FWHM',4.5) or 4.5)
    # shape stars
    cand=[a for a in np.where(on&(gm>15)&(gm<18.8)&(px>20)&(px<NX-21)&(py>20)&(py<NY-21))[0] if isolated(a,24,3.) and not B[int(py[a])-9:int(py[a])+10,int(px[a])-9:int(px[a])+10].any()]
    dist=[np.hypot(px[a]-ox,py[a]-oy) for a in cand]; cand=[cand[k] for k in np.argsort(dist)]; pk=[D[int(round(py[a])),int(round(px[a]))] for a in cand]; sig=np.sqrt(np.median(V[V>0])); cand=[a for a,p in zip(cand,pk) if p>25*sig][:50]
    dx,ix=tr.query(np.c_[px[cand],py[cand]]); P,npsf=build_psf(D,V,B,px[cand],py[cand],fwp); fw=P.fwhm(); R=max(1.6*fw,6.)
    # Gaia stars for the tie
    rows=[]
    for a in np.where(on&(gm>14.5)&(gm<20.8)&np.isfinite(gc)&np.isfinite(per)&((ru<1.4)|~np.isfinite(ru)))[0]:
        if not isolated(a,max(3.2*fw,12),2.5): continue
        ax,ay=int(round(px[a])),int(round(py[a])); r=int(1.3*fw)
        if B[max(ay-r,0):ay+r+1,max(ax-r,0):ax+r+1].any(): continue
        near=[q for q in tr.query_ball_point([px[a],py[a]],R+fw) if np.hypot(ob['x'][q]-px[a],ob['y'][q]-py[a])>.8*fw]
        q=fit(D,V,B,P,px[a],py[a],R,maxmove=2.5)
        if q is None or q['flux']/q['ef']<15 or q['chi2']>8: continue
        if any(ob['flux'][m]>.05*q['flux'] for m in near): continue
        rows.append((a,q['x'],q['y'],q['ex']*.27*max(1,np.sqrt(q['chi2'])),q['ey']*.27*max(1,np.sqrt(q['chi2'])),q['flux'],q['ef'],per[a],q['chi2']))
    rows=np.array(rows); a=rows[:,0].astype(int); wr,wd=W.all_pix2world(rows[:,1],rows[:,2],0); g=dict(a=a,x=rows[:,1],y=rows[:,2],ec=np.hypot((rows[:,3]+rows[:,4])/2,rows[:,7]),de=(gr[a]-wr)*3600*cosd[a],dn=(gd[a]-wd)*3600,col=gc[a],flux=rows[:,5],sn=rows[:,5]/rows[:,6])
    # object: matched peaks within 1 arcsec
    yy,xx=np.mgrid[-40:41,-40:41]; peaks=[]
    for u in np.arange(-4.5,4.6,.75):
        for v in np.arange(-4.5,4.6,.75):
            if np.hypot(u,v)*.27>1.: continue
            q=fit(D,V,B,P,ox+u,oy+v,max(1.1*fw,5),maxmove=3)
            if q and np.hypot(q['x']-ox,q['y']-oy)*.27<=1. and q['flux']>0 and not any(np.hypot(q['x']-p['x'],q['y']-p['y'])<.7 for p in peaks): peaks.append(q)
    edge=float(min(ox,oy,NX-1-ox,NY-1-oy)); n['peaks']=[(round(p['x'],2),round(p['y'],2),round(p['flux']/p['ef'],1)) for p in peaks]
    if not peaks: return None,dict(image=j['image'],reason=f'no source converged within 1.0 arcsec of the claimed place (chip x {ox:.0f}, y {oy:.0f}, edge {edge:.0f} px); '+('all pixels near it are flagged (bad edge columns, bleed or saturation), so no fit is possible' if B[max(int(oy)-5,0):int(oy)+6,max(int(ox)-5,0):int(ox)+6].mean()>.8 else 'pixels are usable'))
    p=max(peaks,key=lambda p:p['flux']/p['ef'])
    nb=[(ob['x'][q],ob['y'][q]) for q in tr.query_ball_point([p['x'],p['y']],R+fw) if np.hypot(ob['x'][q]-p['x'],ob['y'][q]-p['y'])>.8*fw]
    q=fit(D,V,B,P,p['x'],p['y'],R,nb=nb); q=q or p; qw=fit(D,V,B,P,q['x'],q['y'],R,nb=nb,freest=True); qs=fit(D,V,B,P,q['x'],q['y'],max(1.0*fw,4.5))
    q2=fit(D,V,B,P,q['x'],q['y'],R)
    # check: light of the nearest bright star taken out as a median by radius (object left out), then the fit again
    br=[z for z in np.where((gm<17)&(np.hypot(px-q['x'],py-q['y'])<60))[0]]
    if br:
        z=min(br,key=lambda z:np.hypot(px[z]-q['x'],py[z]-q['y'])); rb=int(np.hypot(px[z]-q['x'],py[z]-q['y'])+R+4); jx,jy=int(px[z]),int(py[z]); y1,y2,x1,x2=max(jy-rb,0),min(jy+rb+1,NY),max(jx-rb,0),min(jx+rb+1,NX); YY,XX=np.mgrid[y1:y2,x1:x2]; rr=np.hypot(XX-px[z],YY-py[z]); D2=D.copy(); sub=D[y1:y2,x1:x2]; use2=~B[y1:y2,x1:x2]&(np.hypot(XX-q['x'],YY-q['y'])>1.5*fw); rk=np.arange(0,rb+2,1.5); pr2=[np.median(sub[use2&(np.abs(rr-u)<1)]) if (use2&(np.abs(rr-u)<1)).sum()>8 else 0 for u in rk]; D2[y1:y2,x1:x2]=sub-np.interp(rr,rk,pr2)
        q3=fit(D2,V,B,P,q['x'],q['y'],R,nb=nb); n['bright_star_check']=dict(g=round(float(gm[z]),2),dist_arcsec=round(float(np.hypot(px[z]-q['x'],py[z]-q['y'])*.27),2),shift_px=[round(float(q3['x']-q['x']),3),round(float(q3['y']-q['y']),3)] if q3 else None,sn=round(float(q3['flux']/q3['ef']),2) if q3 else None)
    if len(peaks)>1 or q['flux']/q['ef']<7:  # weak source: best place on a fine grid (flux and sky free), as a check of the start
        n['grid_check_px']=None; gr_=[]
        for u in np.arange(-2,2.01,.1):
            for v in np.arange(-2,2.01,.1):
                Y,X=np.mgrid[int(q['y'])-9:int(q['y'])+11,int(q['x'])-9:int(q['x'])+11]; k=(np.hypot(X-q['x'],Y-q['y'])<=R)&~B[Y,X]; A0=np.array([np.ones(k.sum()),P((X[k]-q['x']-u),(Y[k]-q['y']-v))])/np.sqrt(V[Y,X][k]); d_=D[Y,X][k]/np.sqrt(V[Y,X][k]); c_=np.linalg.lstsq(A0.T,d_,rcond=None)[0]; gr_.append((float(((d_-c_@A0)**2).sum()),float(u),float(v)))
        gr_.sort(); n['grid_check_px']=dict(best=[round(gr_[0][1],2),round(gr_[0][2],2)],chi2_gain=round(min(z[0] for z in gr_ if abs(z[1])<.06 and abs(z[2])<.06)-gr_[0][0],2),one_sigma_half_range=[round((max(z[k] for z in gr_ if z[0]<gr_[0][0]+1)-min(z[k] for z in gr_ if z[0]<gr_[0][0]+1))/2,2) for k in(1,2)])
    # hold out stars of similar faintness near the object, then tie
    s=np.argsort(np.abs(np.log(g['flux']/max(q['flux'],1)))+np.hypot(g['x']-ox,g['y']-oy)/3000); no=len(a); nh=min(3,max(0,no-20)); held=s[:nh]; use=np.ones(no,bool); use[held]=False
    gu={k:v[use] for k,v in g.items()}; od=3 if use.sum()>=120 else 2 if use.sum()>=30 else 1; Rr,ok,_=tie(gu,0,0,q['x'],q['y'],od)
    alt={o:[round(1e3*(tie(gu,0,0,q['x'],q['y'],o)[0][k]['off']-Rr[k]['off']),1) for k in(0,1)] for o in(1,2,3) if use.sum()>o*14}
    dd=np.hypot(gu['x']-q['x'],gu['y']-q['y']); dd[~ok]=1e9; lk=np.argsort(dd)[:20]; cc=(_[lk]); loc=[float(np.average((gu[k2][lk]-cc@Rr[k]['b']),weights=1/(gu['ec'][lk]**2+.02**2))) for k,k2 in((0,'de'),(1,'dn'))]; n['local_tie_residual_20_nearest']=[round(z,4) for z in loc]; n['radius_20_nearest_px']=round(float(dd[lk[-1]]))
    near=np.hypot(gu['x']-q['x'],gu['y']-q['y'])[ok]<900; hr=[]
    for k in held:
        T,_,_=tie(gu,0,0,g['x'][k],g['y'][k],od); c=g['col'][k]-1.2; hr.append(dict(gaia_g=round(float(gm[a[k]]),2),sn=round(float(g['sn'][k]),1),dist_px=round(float(np.hypot(g['x'][k]-ox,g['y'][k]-oy))),de=round(float(T[0]['off']+T[0]['color']*c-g['de'][k]),4),dn=round(float(T[1]['off']+T[1]['color']*c-g['dn'][k]),4),fit_err=round(float(g['ec'][k]),4)))
    r0,d0=[float(z) for z in W.all_pix2world(q['x'],q['y'],0)]; dec=d0+Rr[1]['off']/3600; ra=r0+Rr[0]['off']/3600/np.cos(np.radians(d0))
    # copies in empty places
    rng=np.random.default_rng(j['expnum']); E=[];F0=[];t=0; mb=~B
    while len(E)<200 and t<6000:
        t+=1; u=rng.uniform(25,NX-26); v=rng.uniform(25,NY-26); iu,iv_=int(u),int(v); r=int(R+2)
        if B[iv_-r:iv_+r+1,iu-r:iu+r+1].any() or tr.query([u,v])[0]<2.6*fw: continue
        Y,X=np.mgrid[iv_-r:iv_+r+1,iu-r:iu+r+1]; S=D[iv_-r:iv_+r+1,iu-r:iu+r+1]; M=q['flux']*P((X-u).ravel(),(Y-v).ravel()).reshape(X.shape); VV=V[iv_-r:iv_+r+1,iu-r:iu+r+1]
        z=fit(S+M+rng.normal(size=M.shape)*np.sqrt(np.clip(M,0,None)/GAIN),VV,np.zeros_like(M,bool),P,u-iu+r,v-iv_+r,R)
        A0=np.array([np.ones(M.size),(M/q['flux']).ravel()]); g_=np.hypot(X-u,Y-v).ravel()<=R; F0.append(np.linalg.lstsq(A0[:,g_].T,S.ravel()[g_],rcond=None)[0][1])
        E.append((z['x']-(u-iu+r),z['y']-(v-iv_+r),z['flux']) if z else (np.nan,)*3)
    E=np.array(E); lost=float(np.isnan(E[:,0]).mean()); E=E[np.isfinite(E[:,0])]; cx,cy=max(mad(E[:,0]),0),max(mad(E[:,1]),0); sx,sy=np.std(E,axis=0)[:2]
    cd=W.pixel_scale_matrix*3600; px2=lambda ex,ey:(np.hypot(cd[0,0]*ex,cd[0,1]*ey),np.hypot(cd[1,0]*ex,cd[1,1]*ey))
    ce,cn=px2(max(cx,q['ex']),max(cy,q['ey'])); e0=mad(np.array(F0)); snr=q['flux']/max(e0,q['ef'])
    ix_,iy_=int(round(q['x'])),int(round(q['y'])); r=int(np.ceil(fw)); YY,XX=np.mgrid[max(iy_-r,0):iy_+r+1,max(ix_-r,0):ix_+r+1]; k=(YY<NY)&(XX<NX)&(np.hypot(XX-q['x'],YY-q['y'])<=fw); fg=dq[YY[k],XX[k]]
    dg=np.hypot(px-q['x'],py-q['y']); gi=int(np.argmin(dg))
    n.update(utc_mid=mid.isot[:23]+'Z',ra_deg=round(ra,7),dec_deg=round(dec,7),rms_ra=round(float(np.sqrt(ce**2+Rr[0]['err']**2)),4),rms_dec=round(float(np.sqrt(cn**2+Rr[1]['err']**2)),4),
      centroid_e=round(float(ce),4),centroid_n=round(float(cn),4),tie_e=round(float(Rr[0]['err']),4),tie_n=round(float(Rr[1]['err']),4),sn=round(float(snr),2),sn_fit=round(float(q['flux']/q['ef']),2),width_ratio=round(float(qw['st']),3) if qw else None,width_err=round(float(qw['est']),3) if qw else None,chi2=round(q['chi2'],3),
      n_gaia=int(ok.sum()),n_gaia_near=int(near.sum()),scatter_e=round(Rr[0]['scat'],4),scatter_n=round(Rr[1]['scat'],4),edge_px=round(float(min(q['x'],q['y'],NX-1-q['x'],NY-1-q['y'])),1),flags=sorted(set(int(z) for z in fg if z)),
      x=round(float(q['x']),3),y=round(float(q['y']),3),flux=round(float(q['flux']),1),fwhm_px=round(float(fw),2),n_shape_stars=npsf,tie_order=od,color_e=[round(float(Rr[0]['color']),4),round(float(Rr[0]['ecolor']),4)],color_n=[round(float(Rr[1]['color']),4),round(float(Rr[1]['ecolor']),4)],tie_other_orders_mas=alt,
      neighbors=[[round((nn[0]-q['x'])*.27,2),round((nn[1]-q['y'])*.27,2),round(z/q['flux'],2)] for nn,z in zip(q['nbpos'],q['nbflux'])],nearest_gaia=[round(float(dg[gi]*.27),2),round(float(gm[gi]),2)],
      small_aperture_shift_px=[round(float(qs['x']-q['x']),3),round(float(qs['y']-q['y']),3)] if qs else None,no_neighbor_fit_shift_px=[round(float(q2['x']-q['x']),3),round(float(q2['y']-q['y']),3)] if q2 else None,
      claimed_minus_measured=[round((j['ra']-ra)*3600*np.cos(np.radians(dec)),3),round((j['dec']-dec)*3600,3)],mjd_mid_check_s=round(dt,3) if np.isfinite(dt) else None,mjd_obs_minus_date_obs_s=round(ds,3),initial_shift_px=[round(float(z),2) for z in sh],exptime=ex,noise_scale=round(float(noise),3),copies=dict(n=len(E),lost=round(lost,3),rms_px=[round(float(sx),3),round(float(sy),3)],bias_px=[round(float(np.median(E[:,0])),3),round(float(np.median(E[:,1])),3)]),holdout=hr,seconds=round(time.time()-t0))
    r=17; st=[]
    if r<=ix_<NX-r and r<=iy_<NY-r: st=D[iy_-r:iy_+r+1,ix_-r:ix_+r+1]
    if len(st): np.save(f"{out}/{j['image']}_cut.npy",st)
    return n,None

if __name__=='__main__':
    J=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
    for j in J:
        fo=f"{out}/{j['image']}.json"
        if os.path.exists(fo): continue
        if not all(os.path.exists(q) for q in (j.get('files') or [IMG+f"{j['id']}_{k}.fits" for k in('image','dq','iv')])) or not os.path.exists(j['gaia']): print('waiting',j['image'],flush=True); continue
        try: p,bad=measure(j,out)
        except Exception as x:
            import traceback; traceback.print_exc(); continue
        json.dump(dict(p=p,bad=bad),open(fo,'w')); print(json.dumps(p or bad),flush=True)
    P=[];N=[]
    for j in J:
        fo=f"{out}/{j['image']}.json"
        if not os.path.exists(fo): N.append(dict(image=j['image'],reason='not measured yet')); continue
        z=json.load(open(fo)); (P.append(z['p']) if z['p'] else N.append(z['bad']))
    for p in P:
        no=[]
        if p['edge_px']<20: no.append('closer than 20 px to the chip edge')
        if p['flags']: no.append('flagged pixels within one stellar width')
        if p['sn']<5: no.append('S/N under 5')
        if p['neighbors']: no.append('neighbors fitted together (dx, dy arcsec in chip axes, flux ratio): '+str(p['neighbors']))
        if p['image'][:10]=='c4d_160303': no.append('no calibrated file exists for this frame: the overscan and flat step (and mask) was done by the other code and is shared; star tie and fit are independent; start of exposure from DATE-OBS, about 3 min before the time in the file name')
        if p['image'][:8]=='c4d_1503': no.append('start of exposure from DATE-OBS, about 3 min before the time in the file name')
        if p['mjd_mid_check_s'] is None: no.append('no MJD-END in the header, so the middle of the exposure is checked with MJD-OBS only')
        c=max(abs(p['color_e'][0]),abs(p['color_n'][0]))
        if c>.015: no.append(f'color term: {1e3*p["color_e"][0]:.0f} mas east, {1e3*p["color_n"][0]:.0f} mas north per mag of BP-RP; the object color 1.2 is assumed')
        p['note']='; '.join(no)
    hh=[z for p in P for z in p['holdout']]
    o=dict(object='A5',written_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),method='Elliptical Moffat plus residual table from isolated Gaia stars on the chip; inverse-variance fit of x, y, flux, sky; Gaia DR3 tie with proper motion, polynomial correction to the header solution and a color term (BP-RP 1.2 for the object). rms = centroid error (artificial copies or the fit, the larger) and tie error in squares, without a floor.',positions=P,not_measured=N,inputs=[{k:os.path.basename(v) if k=='gaia' else [os.path.basename(z) for z in v] if k=='files' else v for k,v in j.items()} for j in J],
      holdout=dict(n=len(hh),rms_e=float(np.sqrt(np.mean([z['de']**2 for z in hh]))) if hh else None,rms_n=float(np.sqrt(np.mean([z['dn']**2 for z in hh]))) if hh else None,median_fit_err=float(np.median([z['fit_err'] for z in hh])) if hh else None,note='up to 3 Gaia stars per exposure left out of the tie, closest in flux and place; details in each position'))
    json.dump(o,open(sys.argv[3]+'.tmp','w'),indent=1); os.replace(sys.argv[3]+'.tmp',sys.argv[3])
