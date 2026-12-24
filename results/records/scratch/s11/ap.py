from env import *
import io,requests,warnings,time; warnings.filterwarnings('ignore')
from search import followup as f
from astropy.io import fits
from astropy.wcs import WCS
from astropy.table import Table
from scipy.ndimage import gaussian_filter,map_coordinates
from concurrent.futures import ThreadPoolExecutor
PX=.4; HALF=150; MK=(.6,1.2)
_c={}
def cat(ra,de,half=HALF+20):
    key=(round(ra,3),round(de,3))
    if key in _c: return _c[key]
    c=np.cos(np.radians(de)); q=[(ra+a*half/2/3600/c,de+b*half/2/3600) for a in (-1,1) for b in (-1,1)]
    def one(z):
        for i in range(6):
            try: x=Table.read(io.BytesIO(requests.get('https://www.legacysurvey.org/viewer/ls-dr10/cat.fits',params=dict(ralo=z[0]-half/2/3600/c,rahi=z[0]+half/2/3600/c,declo=z[1]-half/2/3600,dechi=z[1]+half/2/3600),timeout=120).content)); return np.c_[x['ra'],x['dec'],*[np.array(x['flux_'+k],float) for k in 'griz'],[str(t).strip() in('PSF','PSF ') for t in x['type']]] if len(x) else np.zeros((0,7))
            except Exception as e: time.sleep(2)
        raise IOError('catalog')
    with ThreadPoolExecutor(4) as p: _c[key]=np.concatenate(list(p.map(one,q)))
    return _c[key]
class Frame:
    """0.4 arcsec grid of +-150 arcsec round a place, flux in nMgy per square arcsec, stars masked with DR10."""
    def __init__(s,ims,ra,de,band,mcut=24.):
        s.ra,s.de,s.band=ra,de,band; c=np.cos(np.radians(de)); g=np.arange(-HALF,HALF+PX/2,PX); s.g=g; X,Y=np.meshgrid(g,g); RA,DE=ra+X/3600/c,de+Y/3600; V=np.zeros(X.shape); ok=np.zeros(X.shape,bool); T=cat(ra,de); b='griz'.index(band); s.T=T; s.fw=np.nan
        for a,w in ims:
            H,W=a.shape; x,y=w.all_world2pix(RA,DE,0); k=(x>12)&(x<W-13)&(y>12)&(y<H-13)
            if k.sum()<2000: continue
            sc=abs(np.linalg.det(w.pixel_scale_matrix))*3600**2; i0,i1=max(0,int(np.nanmin(x[k]))-12),min(W,int(np.nanmax(x[k]))+13); j0,j1=max(0,int(np.nanmin(y[k]))-12),min(H,int(np.nanmax(y[k]))+13); q=np.array(a[j0:j1,i0:i1],float); bad=~np.isfinite(q)|(q==0); q=np.where(bad,0,q-np.median(q[~bad]))
            # zero point: 2.5 arcsec radius apertures on isolated DR10 point sources of 18 to 21 mag
            F=T[:,2+b]; m=(F>4)&(F<60)&(T[:,6]>0); sx,sy=w.all_world2pix(T[:,0],T[:,1],0); r_=[]
            yy,xx=np.indices(q.shape); R=2.5/np.sqrt(sc)
            for px,py,fl,t0,t1 in zip(sx[m]-i0,sy[m]-j0,F[m],T[m,0],T[m,1]):
                if not(15<px<q.shape[1]-16 and 15<py<q.shape[0]-16): continue
                nb=np.hypot((T[:,0]-t0)*c,T[:,1]-t1)*3600<5
                if T[nb][:,2:6].max(1).sum()>1.1*T[nb][:,2:6].max(1).max(): continue
                yy,xx=np.mgrid[int(py)-14:int(py)+15,int(px)-14:int(px)+15]; z=q[int(py)-14:int(py)+15,int(px)-14:int(px)+15]; d=np.hypot(xx-px,yy-py); r_.append((z[d<R].sum()-np.median(z[d>1.6*R])*(d<R).sum())/fl)
            zp=np.median(r_) if len(r_)>2 else np.nan; s.nz=len(r_); s.zp=zp
            
            if not np.isfinite(zp) or len(r_)<4: continue
            s.nz0=s.nz; v=map_coordinates(gaussian_filter(q,.6),[np.clip(y-j0,0,q.shape[0]-1),np.clip(x-i0,0,q.shape[1]-1)],order=1)/zp/sc; bd=map_coordinates(bad.astype(float),[np.clip(y-j0,0,q.shape[0]-1),np.clip(x-i0,0,q.shape[1]-1)],order=1)>.01; n=k&~bd&~ok; V[n]=v[n]; ok|=n
        s.V,s.ok=V,ok; s.xy=None; mk=np.zeros(X.shape,bool); mx=22.5-2.5*np.log10(np.maximum(T[:,2:6].max(1),1e-3)); 
        for tx,ty,mm in zip((T[:,0]-ra)*c*3600,(T[:,1]-de)*3600,mx):
            if mm>mcut: continue
            r=min(60,1.2+MK[0]*max(0,21.8-mm)**MK[1]); i0,i1=np.searchsorted(g,(tx-r,tx+r)); j0,j1=np.searchsorted(g,(ty-r,ty+r))
            if i0<i1 and j0<j1: mk[j0:j1,i0:i1]|=(X[j0:j1,i0:i1]-tx)**2+(Y[j0:j1,i0:i1]-ty)**2<r*r
        s.good=ok&~mk; s.X,s.Y=X,Y
        if s.good.sum()<5000: raise ValueError('hardly any good pixels'); 
        sd=1.48*np.median(np.abs(V[s.good]-np.median(V[s.good]))); s.good&=np.abs(V-np.median(V[s.good]))<8*sd        # cosmic rays
        k=s.good.astype(float); bk=gaussian_filter(np.where(s.good,V,0),40/PX)/np.maximum(gaussian_filter(k,40/PX),.02); s.D=np.where(s.good,V-bk,0); s.sb=22.5-2.5*np.log10(sd)
    def smooth(s,sig):
        k=gaussian_filter(s.good.astype(float),sig/PX); return np.where(k>.35,gaussian_filter(s.D,sig/PX)/np.maximum(k,.05),np.nan)
    def aper(s,x,y,r,rin=None):
        i0,i1=np.searchsorted(s.g,(x-r,x+r)); j0,j1=np.searchsorted(s.g,(y-r,y+r)); d=(s.X[j0:j1,i0:i1]-x)**2+(s.Y[j0:j1,i0:i1]-y)**2; q=d<r*r
        if rin: q&=d>=rin*rin
        k=s.good[j0:j1,i0:i1]&q; n=q.sum()*PX**2; return (s.D[j0:j1,i0:i1][k].mean()*n if k.sum()>.3*q.sum() and q.sum()>.8*np.pi*(r*r-(rin or 0)**2)/PX**2*.9 else np.nan), k.sum()/max(q.sum(),1)
    def test(s,x=0.,y=0.,name='',seed=1,n=400):
        rng=np.random.default_rng(seed); P=rng.uniform(-HALF+22,HALF-22,(n*3,2)); P=P[np.hypot(P[:,0]-x,P[:,1]-y)>30]; out=dict(name=name,zp_stars=s.nz,sky_rms_mag=round(float(s.sb),2)); g=lambda M,a,b:np.nanmax(np.r_[-99,M[np.hypot(s.X-a,s.Y-b)<3]]) 
        for sig in (1.5,3.):
            M=s.smooth(sig); sd=1.48*np.nanmedian(np.abs(M-np.nanmedian(M))); M=(M-np.nanmedian(M))/sd; jj=np.searchsorted(s.g,y); ii=np.searchsorted(s.g,x); w=int(3/PX)+1
            def pk(a,b):
                i,j=np.searchsorted(s.g,a),np.searchsorted(s.g,b); q=M[max(0,j-w):j+w+1,max(0,i-w):i+w+1]; return np.nanmax(q) if np.isfinite(q).mean()>.5 else np.nan
            v=pk(x,y); c=np.array([pk(*p) for p in P[:n]]); c=c[np.isfinite(c)]; i0=max(0,ii-w); j0=max(0,jj-w); q=M[j0:jj+w+1,i0:ii+w+1]; at=np.unravel_index(np.nanargmax(q),q.shape) if np.isfinite(q).any() else (0,0); out[f's{sig}']=dict(sn=round(float(v),1),off=[round(float(s.g[i0+at[1]]-x),1),round(float(s.g[j0+at[0]]-y),1)],p=round(float((1+(c>=v).sum())/(1+len(c))),4),c99=round(float(np.percentile(c,99)),1))
        for r in (2,5,10,15,20):
            v,fr=s.aper(x,y,r); c=np.array([s.aper(*p,r)[0] for p in P[:n]]); c=c[np.isfinite(c)]; md,sd=np.median(c),1.48*np.median(np.abs(c-np.median(c))); fl=v-md; out[f'r{r}']=[round(float(fl),2),round(float(fl/sd),1),round(float(22.5-2.5*np.log10(fl)),2) if fl>0 else None,round(float(fr),2)]
        return out
def vst(fn,ra,de):
    h=fits.open(fn,memmap=False); o=[]
    for x in h[1:]:
        w=WCS(x.header); X,Y=w.all_world2pix(ra,de,0) if True else 0
        if -900<X<x.header['ZNAXIS1' if 'ZNAXIS1' in x.header else 'NAXIS1']+900 and -900<Y<x.header['ZNAXIS2' if 'ZNAXIS2' in x.header else 'NAXIS2']+900: o.append((x.data,w))
    return o
def decam(ref,ra,de):
    names=set()
    for a in (-.03,0,.03):
        for b in (-.03,0,.03):
            for q in f.legacy_at(ra+a,de+b):
                if ref in q[1]: names.add(q[0])
    return [f.ccd_image(n,'ls-dr10',SC/'ccd') for n in sorted(names)]
