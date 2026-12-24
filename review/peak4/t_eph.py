import json, numpy as np, time
import eph
from astropy.time import Time
J=json.load(open('../../results/followup/peak4_orbit.json')); s=J['barycentric_icrf_state_au_auday']; ep=J['epoch_jd_tdb']
t0=time.time(); O=eph.Orbit(s,ep,2458200,2461500); print('integration s',round(time.time()-t0,2))
print(eph.elements(s,ep))
for ts,site in (('2019-12-11T00:00:00',None),('2026-12-25T00:00:00',None),('2019-12-11T00:00:00',eph.PALOMAR),('2021-12-01T08:00:00',eph.PALOMAR),('2024-12-01T08:00:00',eph.PALOMAR),('2026-12-25T00:00:00',eph.PALOMAR)):
    jd=Time(ts,scale='utc').jd; tdb,o=eph.observer(np.array([jd]),site); ra,de,rho=O.seen(tdb,o); print(ts,'geo' if site is None else 'I41','%.5f %.5f rho %.4f'%(ra[0],de[0],rho[0]))
# size of effects at 2024-12-01
jd=np.array([Time('2024-12-01T08:00:00',scale='utc').jd]); tdb,o=eph.observer(jd); ra0,de0,rho=O.seen(tdb,o)
O2=eph.Orbit(s,ep,2458200,2461500,bodies=(10,)); ra,de,_=O2.seen(tdb,o); print('Sun only vs all, arcsec',eph.off(ra,de,ra0,de0))
O3=eph.Orbit(s,ep,2458200,2461500,bodies=(10,5,6,7,8)); ra,de,_=O3.seen(tdb,o); print('Sun+giants vs all, arcsec',eph.off(ra,de,ra0,de0))
d=O.pos(tdb)-o; rr=np.linalg.norm(d); ra,de=np.degrees(np.arctan2(d[0,1],d[0,0]))%360,np.degrees(np.arcsin(d[0,2]/rr)); print('no light time vs once, arcsec',eph.off(ra,de,ra0,de0),'light time min',rho[0]/eph.C*1440)
ra,de,_=O.seen(tdb+30/86400,eph.observer(jd+30/86400)[1]); print('30 s later, arcsec',eph.off(ra,de,ra0,de0))
ra,de,_=O.seen(tdb,eph.observer(jd,None)[1]); print('geocentre vs Palomar, arcsec',eph.off(ra,de,ra0,de0))
# rate through the year
jj=np.arange(2458800,2459165,5.); tdb,o=eph.observer(jj); ra,de,_=O.seen(tdb,o); tdb2,o2=eph.observer(jj+1/24); ra2,de2,_=O.seen(tdb2,o2); e,n=eph.off(ra2,de2,ra,de); print('rate arcsec/h min max',np.hypot(e,n).min(),np.hypot(e,n).max())
