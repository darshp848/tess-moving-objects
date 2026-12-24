"""Reviewer's own ephemeris code (session R). Barycentric n-body (Sun + Jupiter, Saturn, Uranus, Neptune systems),
positions from JPL Horizons vector tables, light time applied once, observer positions from Horizons (TESS, geocentre)
plus astropy for the site offset. All times TDB as JD unless said otherwise."""
import numpy as np, requests, time, os, json, hashlib
from scipy.interpolate import CubicSpline
from scipy.integrate import solve_ivp
CACHE='/home/user/work-r/horizons/'; os.makedirs(CACHE,exist_ok=True)
C=173.144632674  # au/day
GMS={'10':2.9591220828559115e-04,'5':2.8253458420837780e-07,'6':8.4597151856806587e-08,'7':1.2920249167819693e-08,'8':1.5243589007842762e-08,
     '1':4.9125474514508118e-11,'2':7.2434524861627027e-10,'3':8.9970116036316091e-10,'4':9.5495351057792580e-11}

def vectors(cmd,jd0,jd1,step='1d',center='500@0'):
    key=hashlib.md5(f'{cmd}{jd0:.4f}{jd1:.4f}{step}{center}'.encode()).hexdigest(); f=CACHE+key+'.npy'
    if not os.path.exists(f):
        q=dict(format='text',COMMAND=f"'{cmd}'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'VECTORS'",CENTER=f"'{center}'",
               START_TIME=f"'JD{jd0:.6f}'",STOP_TIME=f"'JD{jd1:.6f}'",STEP_SIZE=f"'{step}'",VEC_TABLE="'2'",CSV_FORMAT="'YES'",
               REF_PLANE="'FRAME'",REF_SYSTEM="'ICRF'",OUT_UNITS="'AU-D'",VEC_CORR="'NONE'",TIME_TYPE="'TDB'")
        for i in range(6):
            try: r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=q,timeout=90,headers={'User-Agent':'python-requests'}).text
            except requests.RequestException as e: r=str(e)
            if '$$SOE' in r: break
            time.sleep(3*(i+1))
        else: raise RuntimeError(r[-800:])
        rows=[[float(l.split(',')[0])]+[float(v) for v in l.split(',')[2:8]] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
        np.save(f,np.array(rows))
    A=np.load(f); return CubicSpline(A[:,0],A[:,1:])

class Sys:
    def __init__(self,jd0,jd1,bodies=('10','5','6','7','8','1','2','3','4')):
        self.b={k:vectors(k,jd0-5,jd1+5,'1d') for k in bodies}
        self.earth=vectors('399',jd0-5,jd1+5,'2h')
    def acc(self,t,r):
        a=np.zeros(3)
        for k,s in self.b.items():
            d=r-s(t)[:3]; a-=GMS[k]*d/np.linalg.norm(d)**3
        return a
    def prop(self,state,epoch,span):
        """dense solution over span=(ja,jb) containing epoch"""
        f=lambda t,y: np.r_[y[3:],self.acc(t,y[:3])]
        o=[]
        for end in span:
            o.append(solve_ivp(f,(epoch,end),state,method='DOP853',rtol=1e-11,atol=1e-13,dense_output=True) if end!=epoch else None)
        lo,hi=o
        def sol(t):
            t=np.atleast_1d(t); out=np.empty((len(t),6))
            for i,x in enumerate(t): out[i]=(hi.sol(x) if x>=epoch else lo.sol(x)) if (hi if x>=epoch else lo) is not None else state
            return out
        return sol

def observe(sol,t,obs):
    """Astrometric direction: object at t - light time, observer at t. obs: array (n,3) barycentric. Returns ra, dec (deg), dist (au)."""
    t=np.atleast_1d(t); lt=np.zeros(len(t))
    for _ in range(4):
        d=sol(t-lt)[:,:3]-obs; D=np.linalg.norm(d,axis=1); lt=D/C
    return np.degrees(np.arctan2(d[:,1],d[:,0]))%360, np.degrees(np.arcsin(d[:,2]/D)), D

def site_offset(jd_utc,lon,lat,h):
    """GCRS offset (au) of a ground site, aligned with ICRF axes."""
    from astropy.coordinates import EarthLocation
    from astropy.time import Time
    import astropy.units as u
    from astropy.utils import iers
    iers.conf.auto_download=False; iers.conf.auto_max_age=None
    p,_=EarthLocation.from_geodetic(lon*u.deg,lat*u.deg,h*u.m).get_gcrs_posvel(Time(jd_utc,format='jd',scale='utc'))
    return p.xyz.to_value(u.au).T

def utc2tdb(jd_utc):
    from astropy.time import Time
    return Time(jd_utc,format='jd',scale='utc').tdb.jd
