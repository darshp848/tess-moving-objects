import sys,json
from pathlib import Path
sys.path.insert(0,'transits')
import search_transits as B
import numpy as np
from astropy.io import fits
rows=B.catalog()
p=1.0718794523613338;epoch=3182.7374797758694;dur=3.8352/24
def read(path):
    t,y,_,_,_,_=B.read_data(path,path.stem)
    with fits.open(path) as h:
        tc=h[1].data
        ok=np.isfinite(tc['TIME']+tc['TIMECORR'])
        corr=np.interp(t,tc['TIME'][ok],tc['TIMECORR'][ok])
        cam=int(h[0].header['CAMERA']);ccd=int(h[0].header['CCD'])
    return t,t-corr,y,cam,ccd
base=B.SECTOR/'fits'
t,st,_,c,cc=read(base/'158623531.fits')
out=[]
for path in base.glob('*.fits'):
    a,u,y,cam,ccd=read(path)
    m=~B.matching_masks(a,rows[path.stem]);a=a[m];y=y[m];u=u[m]
    offset=u+np.interp(u,st,t-st)
    z=[]
    for k in range(-1,30):
        d=offset-(epoch+k*p)
        l=(d> -1.35*dur)&(d<-.63*dur)
        r=(d<1.35*dur)&(d>.63*dur)
        q=abs(d)<.5*dur
        if min(l.sum(),r.sum(),q.sum())<32:continue
        fit=np.polyfit(d[l|r],y[l|r],1)
        z.append(float(1e6*np.median(1-y[q]/np.polyval(fit,d[q]))))
    if len(z)<5:continue
    out.append(dict(tic=path.stem,camera=cam,ccd=ccd,n=len(z),mean_ppm=np.mean(z),se_ppm=np.std(z,ddof=1)/np.sqrt(len(z))))
Path('same_time.json').write_text(json.dumps(out,indent=2))
print(c,cc,len(out),sorted(out,key=lambda r:-r['mean_ppm']/r['se_ppm'])[:3])
print('same camera',[(a['tic'],round(a['mean_ppm']/a['se_ppm'],2)) for a in out if a['camera']==c])

