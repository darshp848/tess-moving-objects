import sys; sys.path[:0]=['/home/user/lk/tools/p','/home/user/lk','/home/user/lk/tools/c']
import numpy as np, third
from lite import link, ephem
print('planet table', link.PT[0], link.PT[-1])
L=[('s0020_1_2','fast',738,732),('s0047_1_1','fast',1367,617)]; q,D,P=third.cloud([third.track(*a) for a in L],n=60)
for y in (2005,2008,2009.95,2011.87,2014,2017,2020,2022,2024,2026.3):
    ts=np.array([2451545+365.25*(y-2000)]); o=ephem.earth(ts).reshape(1,3) if link.PT[0]<ts[0]<link.PT[-1] else None
    if o is None: print(y,'outside'); continue
    U=np.array([link.model(p,D.F,D.o0,D.t0,ts,o,link.PT[0],link.PP,link.MASS)[0] for p in P]); m=np.median(U,0); m/=np.linalg.norm(m); ra=np.degrees(np.arctan2(m[1],m[0]))%360; dec=np.degrees(np.arcsin(m[2])); f=link.frame_at(ra,dec); print(y,'RA %.3f Dec %.3f spread arcsec'%(ra,dec),(np.std(link.plane(U,f),0)*link.AS).round(1))
