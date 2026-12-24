"""Rule 3: joint S/N of the four exposures of 27 April 2019 on one offset from the middle orbit. Steps: depth, inject, control, look (separately)."""
import sys,json,pickle; sys.path[:0]=['/home/user/tess-moving-objects']
import numpy as np
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.ndimage import gaussian_filter,median_filter,map_coordinates,maximum_filter
from search import followup as f; from pathlib import Path
import warnings; warnings.filterwarnings('ignore')
D0=Path('/home/user/data/fu/s0011_1_2_fast_224_1538'); D=D0/'dec'; PX=.263
class Im:
    """One CCD: background removed, S/N map with a Gaussian of the measured star width. Mask code 7 (moving) is kept."""
    def __init__(s,ref,filt=None,add=None,width=None,crop=(219.0074,-37.5357,1150)):
        p=sorted(D.glob(ref+'_ooi_*.fits'))[0] if '_oo' not in ref else D/(ref+'.fits'); h=fits.open(p)[0]; s.ref=ref; s.h=h.header; s.d=h.data.astype(float); q=fits.open(str(p).replace('_ooi_','_ood_'))[0].data; s.w=WCS(h.header); s.zp=h.header.get('MAGZERO',0.); s.exp=h.header.get('EXPTIME',0.); s.filt=h.header.get('FILTER','?')[0]
        s.t=h.header.get('MJD-OBS',0.)+s.exp/2/86400; s.bad=~np.isfinite(s.d)|((q>0)&(q!=7)); s.fw=width or s.star(s.d,s.bad)
        if crop: X,Y=map(int,s.w.all_world2pix(crop[0],crop[1],0)); r=crop[2]; x0,y0=max(X-r,0),max(Y-r,0); s.d=s.d[y0:Y+r,x0:X+r].copy(); s.bad=s.bad[y0:Y+r,x0:X+r].copy(); s.w.wcs.crpix=s.w.wcs.crpix-[x0,y0]
        q=None; h=None
        s.h=None; s.s=s.fw/2.355; s.add=[]; s.build(add)
    @staticmethod
    def star(d,bad):
        a=d-np.nanmedian(d); G=gaussian_filter(np.where(bad,0,a),1.5); n=1.48*np.median(np.abs(G)); p=np.argwhere((G==maximum_filter(G,15))&(G>40*n)&(G<400*n)); w=[]
        for y,x in p[:600]:
            if 15<y<d.shape[0]-15 and 15<x<d.shape[1]-15:
                c=a[y-10:y+11,x-10:x+11]
                if bad[y-10:y+11,x-10:x+11].any(): continue
                r=np.hypot(*np.mgrid[-10:11,-10:11]); c=c-np.median(c[r>8]); pk=np.sort(c[r<2])[-3:].mean(); w.append(2*np.sqrt((c>pk/2)[r<7].sum()/np.pi))
        return float(np.median(w))
    def build(s,add=None):
        d=s.d
        if add:
            d=d.copy()
            for x,y,m in add:
                X,Y=int(round(x)),int(round(y)); yy,xx=np.mgrid[max(Y-14,0):min(Y+15,d.shape[0]),max(X-14,0):min(X+15,d.shape[1])]
                if yy.size: d[yy,xx]+=10**(.4*(s.zp-m))/(2*np.pi*s.s**2)*np.exp(-((xx-x)**2+(yy-y)**2)/2/s.s**2)
        k=32; b=np.where(s.bad,np.nan,d); H,W=d.shape; ny,nx=H//k,W//k; g=np.nanmedian(b[:ny*k,:nx*k].reshape(ny,k,nx,k),axis=(1,3)); g=median_filter(np.where(np.isfinite(g),g,np.nanmedian(g)),5); yy,xx=np.indices(d.shape)
        bg=map_coordinates(g,[(yy+.5)/k-.5,(xx+.5)/k-.5],order=1,mode='nearest'); a=np.where(s.bad,0,d-bg); w=gaussian_filter((~s.bad).astype(float),s.s); G=np.where(w>.6,gaussian_filter(a,s.s),np.nan); K=64; e=G[:H//K*K,:W//K*K].reshape(H//K,K,W//K,K); md=np.nanmedian(e,axis=(1,3),keepdims=True); sd=1.4826*np.nanmedian(np.abs(e-md),axis=(1,3)); sd=median_filter(np.where(np.isfinite(sd),sd,np.nanmedian(sd)),5)
        s.sd=map_coordinates(sd,[(yy+.5)/K-.5,(xx+.5)/K-.5],order=1,mode='nearest'); s.sn=np.nan_to_num(G/s.sd,nan=-99.); s.ap=1/(4*np.pi*s.s**2); s.a=a; s.depth=float(s.zp-2.5*np.log10(5*np.median(s.sd)/s.ap))
    def flux_scale(s): return s.sd/s.ap*10**(.4*(25-s.zp))
    def sample(s,ra,de,M=None):
        x,y=s.w.all_world2pix(ra,de,0); m=s.sn if M is None else M; o=map_coordinates(m,[y,x],order=1,cval=-99.); return np.where(o<-20,np.nan,o)
EXP=['c4d_190427_010314','c4d_190427_062432','c4d_190427_063350','c4d_190427_064909']
def load(): return [Im(r) for r in EXP if list(D.glob(r+'_ooi_*'))]
if __name__=='__main__':
    for m in load(): print(m.ref,m.filt,'zp',m.zp,'FWHM px',round(m.fw,2),'"',round(m.fw*PX,2),'depth 5 sigma',round(m.depth,2),'masked',round(float(m.bad.mean()),3),'t',m.t,flush=True)
