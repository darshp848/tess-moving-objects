"""Astrometric tie of a chip to Legacy Surveys sources: coarse offset from the histogram of all pairs, then an affine fit."""
from frame import *; from scipy.ndimage import maximum_filter
def centroid(d,a,b,s0=2.):
    s=d[a-9:a+10,b-9:b+10]
    if s.shape!=(19,19): return None
    yy,xx=np.mgrid[-9:10,-9:10]; cx=cy=0.
    for _ in range(15): g=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*s0**2))*s; t=g.sum(); cx,cy=cx+2*((g*(xx-cx)).sum()/t),cy+2*((g*(yy-cy)).sum()/t)
    if not np.hypot(cx,cy)<3: return None
    r2=(xx-cx)**2+(yy-cy)**2; z=np.arange(.8,6,.1); return b+cx,a+cy,z[int(np.argmax([(s*np.exp(-r2/2/v**2)).sum()/v for v in z]))],s.max()
def tie(A,w,cat,mjd=None,span=300,thr=20):
    """cat: ra, dec, psf flag. Returns dict(T: affine from header pixels to true pixels, n, rms px, sig px) or None."""
    SN,F,s,d,ok=smap(A,w,1.6); p=np.argwhere((SN==maximum_filter(SN,9))&(SN>thr)); gx,gy=w.all_world2pix(cat['ra'],cat['dec'],0)
    if len(p)<4: return None
    dx=(p[:,1][:,None]-gx[None]).ravel(); dy=(p[:,0][:,None]-gy[None]).ravel(); k=(abs(dx)<span)&(abs(dy)<span); x,y=dx[k],dy[k]
    if len(x)<4: return None
    c=np.array([((x-a)**2+(y-b)**2<7**2).sum() for a,b in zip(x,y)]); j=int(c.argmax())
    if c[j]<4: return None
    T=np.array([[x[j],0,0],[y[j],0,0]]); C=[q for q in (centroid(d,a,b) for a,b in p) if q is not None]; C=np.array(C); x0,y0=A.shape[1]/2,A.shape[0]/2; f=lambda T,X,Y:(X+T[0,0]+T[0,1]*(X-x0)/1000+T[0,2]*(Y-y0)/1000,Y+T[1,0]+T[1,1]*(X-x0)/1000+T[1,2]*(Y-y0)/1000); lim=9.
    for it in range(8):
        X,Y=f(T,gx,gy); D=np.hypot(C[:,0][:,None]-X[None],C[:,1][:,None]-Y[None]); i=D.argmin(1); m=D[np.arange(len(C)),i]<lim; n=int(m.sum())
        if n<4: return None
        M=np.c_[np.ones(n),(gx[i[m]]-x0)/1000,(gy[i[m]]-y0)/1000]; use=slice(0,3) if n>=8 else slice(0,1); T=np.zeros((2,3))
        for q,tr in ((0,C[m,0]-gx[i[m]]),(1,C[m,1]-gy[i[m]])): T[q,use]=np.linalg.lstsq(M[:,use],tr,rcond=None)[0]
        X,Y=f(T,gx,gy); e=np.hypot(C[m,0]-X[i[m]],C[m,1]-Y[i[m]]); lim=max(1.2,min(lim,4*np.median(e)))
    psf=cat['psf'][i[m]]; return dict(f=lambda X,Y,T=T:f(T,X,Y),T=T,n=n,rms=float(np.sqrt((e**2).mean()/2)),sig=float(np.median(C[m,2][psf])) if psf.sum()>2 else float(np.median(C[m,2])),d=d,npsf=int(psf.sum()))
def refs(ra,de,rad,layer,W,lim=22.):
    t=lsraw(ra,de,rad,layer,W); fl=t['flux_r'] if np.median(t['flux_r'])>0 else t['flux_z']; r=22.5-2.5*np.log10(np.maximum(fl,1e-3)); k=(r<lim)&(r>15); return dict(ra=np.array(t['ra'][k]),dec=np.array(t['dec'][k]),psf=np.array([str(v).strip()=='PSF' for v in t['type'][k]]))
