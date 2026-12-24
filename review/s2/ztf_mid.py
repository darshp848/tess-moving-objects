"""Unknown source: stack only images near mid-sector, where the control shows my path is good to 1.5 arcsec."""
import sys,os,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from ztf import *
R='/home/user/tess-moving-objects/review/s2/'
o=json.load(open(R+'tess_orbit_robust14.json')); F=json.load(open(R+'tess_family.json')); T0=o['T0']; JM=2458367.82; jd0,jd1=JM-16,JM+16
S=eph.Sys(jd0-10,jd1+10); orb=Orbit(o['p'],T0,jd0,jd1,S); rows=json.load(open(D+f'list_{jd0:.1f}_{jd1:.1f}.json'))
ok,P,jd,ra,dec,dist=run(orb,rows,verbose=False); t=jd[ok]
print('images per 4-day block from mid-sector:',{int(a):int(((t-JM>=a)&(t-JM<a+4)).sum()) for a in range(-16,16,4)})
for lab,p in [('vr 0 (fixed in advance)',o['p'])]+[('vr %+.2f'%f['vr'],f['p']) for f in F['family'] if 'dfix' not in f and abs(f['vr']) in (0.05,0.1,0.15000000000000002) or 'dfix' not in f and abs(abs(f['vr'])-0.15)<1e-6]:
    o2=Orbit(p,T0,jd0,jd1,S); r2,d2,_=o2.ground(t); dx=(r2-ra[ok])*np.cos(np.radians(dec[ok]))*3600; dy=(d2-dec[ok])*3600
    for w in (4,6,8):
        sel=abs(t-JM)<=w; s2,f2,_=snmap(P,sel,dx,dy); report(s2,f2,f'{lab}, within {w} d ({int(sel.sum())} images; path differs from vr 0 by at most {np.hypot(dx,dy)[sel].max():.1f}")')
