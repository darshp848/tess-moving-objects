"""The orbit program on a known object: (84922) 2003 VS2 (36.5 au). JPL Horizons places from W84 at the seven times, once exact, once with errors like ours."""
import json,re,requests,numpy as np; import orb; from ofit import data,els,T0; from astropy.time import Time
ns,m,ra,de,sE,sN=data(); H='https://ssd.jpl.nasa.gov/api/horizons.api'
def hz(**k): return requests.get(H,params=dict(format='text',OBJ_DATA='NO',MAKE_EPHEM='YES',**k),timeout=120,headers={'User-Agent':'python-astro-client/1.0'}).text
def places(cmd,mjd,extra="1"):
    t=hz(COMMAND=f"'{cmd}'",EPHEM_TYPE='OBSERVER',CENTER="'W84@399'",TLIST=' '.join("'%.8f'"%(2400000.5+v) for v in mjd),TLIST_TYPE='JD',QUANTITIES=f"'{extra}'",CSV_FORMAT='YES',ANG_FORMAT='DEG',EXTRA_PREC='YES',CAL_FORMAT='JD'); 
    try: return [[c.strip() for c in l.split(',')] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
    except Exception: raise RuntimeError(t[:500])
if __name__=='__main__':
    r=places('84922;',m); Q=np.array([[float(l[3]),float(l[4])] for l in r]); v=hz(COMMAND="'84922;'",EPHEM_TYPE='VECTORS',CENTER="'500@0'",TLIST="'%.6f'"%T0,TLIST_TYPE='JD',OUT_UNITS='AU-D',REF_PLANE='FRAME',CSV_FORMAT='YES',VEC_TABLE='2'); x=np.array([float(c) for c in v.split('$$SOE')[1].split('$$EOE')[0].split(',')[2:8]]); print('state',x)
    jd,P=orb.site(m); p=orb.places(x,jd,P,T0)[0]; cd=np.cos(np.radians(Q[:,1])); print('program minus Horizons (mas) E',((p[:,0]-Q[:,0])*cd*3.6e6).round(1),'N',((p[:,1]-Q[:,1])*3.6e6).round(1)); print('true',orb.el(x,T0))
    g=np.random.default_rng(7); a=Q[:,0]+g.normal(size=len(m))*sE/3600/cd; d=Q[:,1]+g.normal(size=len(m))*sN/3600; dxs=x*1.0; dxs[:3]*=1.003; y,C,q,c2=orb.fit(dxs,T0,jd,P,a,d,sE,sN); print('fit with errors: chi2 %.1f'%c2,els(y,C))
