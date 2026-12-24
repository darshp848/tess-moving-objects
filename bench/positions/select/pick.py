"""Choose exposures by calculation only (no pixels). Fixed seed, rules in README."""
import numpy as np,json
from astropy.time import Time
from astropy.coordinates import get_sun,SkyCoord
import astropy.units as u
a=np.load('ccds.npy'); used={int(l.split('-')[0]) for l in open('used_chips.txt')}
_,i,inv=np.unique(a['expnum'],return_index=True,return_inverse=True); n=np.bincount(inv); ra=np.zeros(len(i)); de=np.bincount(inv,a['dec'])/n
x=np.bincount(inv,np.cos(np.radians(a['ra'])))/n; y=np.bincount(inv,np.sin(np.radians(a['ra'])))/n; ra=np.degrees(np.arctan2(y,x))%360
fw=np.bincount(inv,a['fwhm'])/n*.262; E=a[i]; f=np.array([s.decode().strip() for s in E['filter']])
s=(n>=50)&np.isin(f,list('griz'))&(E['exptime']>=30)&(E['exptime']<=100)&(fw<1.35)&~np.isin(E['expnum'],list(used))
c=SkyCoord(ra*u.deg,de*u.deg); ecl=c.barycentrictrueecliptic; s&=(abs(ecl.lat.deg)<6)&(abs(c.galactic.b.deg)>30)&(E['airmass']<1.8 if 'airmass' in E.dtype.names else True)
sun=get_sun(Time(E['mjd_obs'],format='mjd')).geocentrictrueecliptic.lon.deg if False else None
T=Time(E['mjd_obs'],format='mjd'); L=(280.46+0.9856474*(E['mjd_obs']-51544.5)); g=np.radians(357.528+0.9856003*(E['mjd_obs']-51544.5)); L=(L+1.915*np.sin(g))%360
el=abs((ecl.lon.deg-L+180)%360-180); s&=(el>95)&(el<135)
print(s.sum(),{b:int((s&(f==b)).sum()) for b in 'griz'})
rng=np.random.default_rng(20261224); out=[]; nights=set()
night=np.floor(E['mjd_obs']-.625).astype(int)
idx=np.where(s)[0]; rng.shuffle(idx)
for k in range(9):
    for b in 'griz':
        for j in idx:
            if f[j]==b and night[j] not in nights:
                nights.add(night[j]); out.append(dict(exp=int(E['expnum'][j]),band=b,ex=float(E['exptime'][j]),mjdobs=float(E['mjd_obs'][j]),ra=float(ra[j]),dec=float(de[j]),fwhm=float(fw[j]),elong=float(el[j]),airmass=float(E['airmass'][j]) if 'airmass' in E.dtype.names else None,propid=E['propid'][j].decode())); break
json.dump(out,open('exp.json','w'),indent=1)
for o in out: print(o)
