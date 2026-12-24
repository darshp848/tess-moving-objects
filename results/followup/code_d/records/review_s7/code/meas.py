"""Reviewer's own measurement: Gaussian fit and aperture S/N at a place, in every cutout held for a tag."""
import sys,glob,pickle,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
from scipy.optimize import least_squares
from scipy.ndimage import label, maximum_filter, gaussian_filter
D='/home/user/data/fu/review_s7/dl/'
def load(fn):
    d=pickle.load(open(fn,'rb')); h=fits.Header.fromstring(d['hdr']); w=WCS(h); d['w']=w; d['fwhm']=h.get('FWHM'); d['h']=h; d['h0']=fits.Header.fromstring(d['hdr0']); return d
def prep(d):
    im=d['im'].astype(float); bad=(d['dq']!=0)|~np.isfinite(im)|(im==0)
    v=im[~bad]; med=np.median(v); sd=1.4826*np.median(abs(v-med)); 
    for _ in range(3): k=abs(v-med)<3*sd; med=np.median(v[k]); sd=1.4826*np.median(abs(v[k]-med))
    return im-med,bad,sd
def gfit(im,x,y,fw,box=7):
    xi,yi=int(round(x)),int(round(y)); sl=np.s_[yi-box:yi+box+1,xi-box:xi+box+1]; z=im[sl]
    if z.shape!=(2*box+1,2*box+1): return None
    yy,xx=np.mgrid[yi-box:yi+box+1,xi-box:xi+box+1]; s0=fw/2.355
    f=lambda p:(p[0]*np.exp(-((xx-p[1])**2+(yy-p[2])**2)/2/p[3]**2)+p[4]-z).ravel()
    o=least_squares(f,[max(z[box-1:box+2,box-1:box+2].max(),1),x,y,s0,0.],bounds=([0,x-3,y-3,0.5,-np.inf],[np.inf,x+3,y+3,6,np.inf])); return o.x
def aper(im,bad,x,y,r,rin,rout):
    xi,yi=int(round(x)),int(round(y)); R=int(rout)+2; 
    if yi-R<0 or xi-R<0 or yi+R+1>im.shape[0] or xi+R+1>im.shape[1]: return None
    yy,xx=np.mgrid[yi-R:yi+R+1,xi-R:xi+R+1]; q=np.hypot(xx-x,yy-y); z=im[yi-R:yi+R+1,xi-R:xi+R+1]; b=bad[yi-R:yi+R+1,xi-R:xi+R+1]
    a=q<=r; s=(q>rin)&(q<=rout)&~b
    if b[a].any() or s.sum()<30: return None
    return z[a].sum()-np.median(z[s])*a.sum()
def snr(d,ra,de,nrand=600,seed=1):
    """aperture S/N at a sky place; noise from the same aperture at random clean places of the cutout"""
    im,bad,sd=prep(d); x,y=[float(v) for v in d['w'].all_world2pix(ra,de,0)]; x-=d['x0']; y-=d['y0']; fw=d['fwhm'] or 4.; r=0.75*fw; rin,rout=2.2*fw,3.6*fw
    f=aper(im,bad,x,y,r,rin,rout)
    rng=np.random.default_rng(seed); F=[]
    for _ in range(nrand):
        a,b=rng.uniform(30,im.shape[1]-30),rng.uniform(30,im.shape[0]-30); v=aper(im,bad,a,b,r,rin,rout)
        if v is not None: F.append(v)
    F=np.array(F); m=np.median(F); s=1.4826*np.median(abs(F-m)); return (None if f is None else f/s),f,s,(x,y),im,bad,fw,F
def stars(im,bad,sd,fw,lo=15,hi=None):
    """isolated peaks for the PSF width and for the WCS check"""
    g=gaussian_filter(np.where(bad,0,im),fw/2.355); gs=1.4826*np.median(abs(g-np.median(g))); pk=(g==maximum_filter(g,15))&(g>lo*gs); ys,xs=np.where(pk); out=[]
    for x,y in zip(xs,ys):
        if min(x,y)<12 or x>im.shape[1]-13 or y>im.shape[0]-13 or bad[y-4:y+5,x-4:x+5].any(): continue
        p=gfit(im,x,y,fw)
        if p is not None: out.append((p[1],p[2],p[0],p[3]*2.355,g[y,x]/gs))
    return np.array(out).reshape(-1,5)
if __name__=='__main__':
    tag,ra,de=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); own=sys.argv[4:]   # own: c4d prefixes of the night of the object
    for fn in sorted(glob.glob(D+tag+'__*.pkl'),key=lambda f:pickle.load(open(f,'rb'))['mjd']):
        d=load(fn); sn,f,s,(x,y),im,bad,fw,F=snr(d,ra,de); st=stars(im,bad,0,fw); med_fw=np.median(st[:,3])*0.2637 if len(st) else np.nan
        line='%s %s %5.0fs mjd %.4f hdr FWHM %.2f" stars %2d med FWHM %.2f"  S/N at place %s'%(d['c4d'],d['band'],d['expt'],d['mjd'],fw*0.2637,len(st),med_fw,'masked/edge' if sn is None else '%+.1f'%sn)
        if any(d['c4d'].startswith(o) for o in own) and sn is not None:
            p=gfit(im,x,y,fw)
            # best aperture S/N within 1.5" (peak search)
            best=max(((aper(im,bad,x+a,y+b,0.75*fw,2.2*fw,3.6*fw) or -9e9)/s,a,b) for a in np.arange(-5,5.1,1) for b in np.arange(-5,5.1,1))
            r2,d2=d['w'].all_pix2world(p[1]+d['x0'],p[2]+d['y0'],0); off=((float(r2)-ra)*np.cos(np.radians(de))*3600,(float(d2)-de)*3600)
            line+='  | fit: RA %.6f Dec %.6f (E %+.2f N %+.2f" from claim) FWHM %.2f" amp/sd %.1f; best S/N in 1.3" %.1f'%(r2,d2,*off,p[3]*2.355*0.2637,p[0]/np.std(im[~bad][abs(im[~bad])<5*np.std(im[~bad])]),best[0])
        print(line,flush=True)
