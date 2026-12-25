import json,sys,numpy as np
A=json.load(open(sys.argv[1]+'/wt/three-1/three/positions.json'))['A35']['positions']
import fit as F
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
s=np.load('s_all.npy'); infile={r['id'] for r in F.rows}; tr=F.integ(s,F.N,F.H,F.PS,F.PP,F.GMS,F.GMP); out=[]
for a in A:
    if a['image'] in infile: continue
    T=Time(a['utc_mid'].rstrip('Z'),scale='utc'); jd=T.tdb.jd
    if jd<F.t0+2: out.append(dict(image=a['image'],note='before the span of the reviewer integration, not tested')); continue
    lon,rc,rs=F.STN[a['stn']]; R=6378.137
    loc=EarthLocation.from_geocentric(rc*R*np.cos(np.radians(lon))*u.km,rc*R*np.sin(np.radians(lon))*u.km,rs*R*u.km)
    o=F.earth(jd)+loc.get_gcrs_posvel(T)[0].xyz.to_value(u.au); lt=0
    for _ in range(4):
        d=F.pos_at(tr,jd-lt)-o; rho=np.linalg.norm(d); lt=rho/F.C
    pra=np.degrees(np.arctan2(d[1],d[0]))%360; pde=np.degrees(np.arcsin(d[2]/rho))
    de=(a['ra_deg']-pra)*3600*np.cos(np.radians(pde)); dn=(a['dec_deg']-pde)*3600
    out.append(dict(image=a['image'],utc=a['utc_mid'],sn=a['sn'],off_east=round(de,3),off_north=round(dn,3),err=[a['rms_ra'],a['rms_dec']])); 
for o in out: print(o)
json.dump(out,open('leftout.json','w'),indent=1)
