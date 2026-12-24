"""Reviewer: Pan-STARRS1 stack cutouts (fitscut) at the 2015 places; aperture S/N against random places."""
import io,requests,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
UA={'User-Agent':'python-requests'}
def ap(d,x,y,r=3.0):
    yy,xx=np.mgrid[int(y)-14:int(y)+15,int(x)-14:int(x)+15]; q=np.hypot(xx-x,yy-y); z=d[int(y)-14:int(y)+15,int(x)-14:int(x)+15]
    if z.shape!=(29,29) or not np.isfinite(z[q<=r]).all(): return None
    s=(q>7)&(q<=12)&np.isfinite(z); return z[q<=r].sum()-np.median(z[s])*(q<=r).sum()
for name,ra,de in (('10 Jan 2015',115.0400432,4.9045015),('8 Mar 2015 (A)',113.9773130,5.2031079)):
    t=requests.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py',params=dict(ra=ra,dec=de,filters='grizy',type='stack'),headers=UA,timeout=(10,60)).text.splitlines(); h=t[0].split()
    for l in t[1:]:
        r=dict(zip(h,l.split()))
        try:
            b=requests.get('https://ps1images.stsci.edu/cgi-bin/fitscut.cgi',params=dict(ra=ra,dec=de,size=480,format='fits',red=r['filename']),headers=UA,timeout=(10,120)).content; f=fits.open(io.BytesIO(b))[0]; d=f.data.astype(float); w=WCS(f.header)
            x,y=[float(v) for v in w.all_world2pix(ra,de,0)]; rng=np.random.default_rng(2); F=[v for v in (ap(d,a,b_) for a,b_ in rng.uniform(20,460,(800,2))) if v is not None]; F=np.array(F); s=1.4826*np.median(abs(F-np.median(F)))
            best=max((ap(d,x+i,y+j) or -9e9)/s for i in (-2,-1,0,1,2) for j in (-2,-1,0,1,2)); v=ap(d,x,y)
            print(f'{name} PS1 {r["filter"]} stack: S/N at the place {"masked" if v is None else "%+.1f"%(v/s)}, highest within 0.5": {best:+.1f}; share of random places above 3.5: {np.mean(F/s>3.5):.3f}',flush=True)
        except Exception as e: print(name,r.get('filter'),'failed',str(e)[:80],flush=True)
