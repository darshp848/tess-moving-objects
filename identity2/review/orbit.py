import sys, json, numpy as np, warnings
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import EarthLocation
from astropy.utils import iers
import astropy.units as u
iers.conf.auto_download=False; warnings.filterwarnings('ignore')
R=sys.argv[1]
K=SPK.open(R+'/eph/de440s.bsp')
AU=149597870.7; c=299792.458*86400/AU
# GM km^3/s^2 (DE440) -> au^3/d^2
GMk={10:132712440041.279419,1:22031.868551,2:324858.592,3:403503.235625,4:42828.375816,5:126712764.1,6:37940584.8418,7:5794556.4,8:6836527.10058}
GM={k:v*86400**2/AU**3 for k,v in GMk.items()}
def bpos(b,jd): return K[0,b].compute(jd)/AU
def acc(t,s):
    r=s[:3]; a=np.zeros(3)
    for b,g in GM.items():
        d=bpos(b,t)-r; a+=g*d/np.dot(d,d)**1.5
    return np.concatenate([s[3:],a])
def propagate(state,epoch,jds):
    jds=np.atleast_1d(jds); lo=min(jds.min(),epoch)-2; hi=max(jds.max(),epoch)+2
    sols=[]
    for end in (lo,hi):
        sols.append(solve_ivp(acc,(epoch,end),state,method='DOP853',rtol=1e-11,atol=1e-13,dense_output=True))
    def f(t): return (sols[0].sol(t) if t<epoch else sols[1].sol(t))
    return f
def earth(jd): return (K[0,3].compute(jd)+K[3,399].compute(jd))/AU
def radec(f,jd_tdb,obs):
    lt=0
    for _ in range(3):
        p=f(jd_tdb-lt)[:3]-obs; d=np.linalg.norm(p); lt=d/c
    return np.degrees(np.arctan2(p[1],p[0]))%360, np.degrees(np.arcsin(p[2]/d)), d
SITES={'mosaic':EarthLocation.of_site('kpno') if False else EarthLocation.from_geodetic(-111.5997*u.deg,31.9641*u.deg,2120*u.m),
       '90prime':EarthLocation.from_geodetic(-111.6004*u.deg,31.9629*u.deg,2071*u.m),
       'cfht':EarthLocation.from_geodetic(-155.4688*u.deg,19.8253*u.deg,4204*u.m)}
def load():
    P=json.load(open('/home/user/tess-moving-objects/identity2/results/A13_all_passes.json'))
    obs=[]
    for e in P:
        t=Time(e['mid'],format='mjd',scale='utc'); loc=SITES[e['ccd'].split()[0]]
        gp,_=loc.get_gcrs_posvel(t)
        o=earth(t.tdb.jd)+gp.xyz.to(u.au).value
        obs.append(dict(name=e['ccd'],jd=t.tdb.jd,ra=e['peak']['ra'],dec=e['peak']['dec'],o=o,night=int(e['mid']+0.2)))
    return obs
def resid(x,epoch,obs):
    f=propagate(x,epoch,[o['jd'] for o in obs]); r=[]
    for o in obs:
        ra,dec,_=radec(f,o['jd'],o['o'])
        r+= [((ra-o['ra']+180)%360-180)*np.cos(np.radians(o['dec']))*3600, (dec-o['dec'])*3600]
    return np.array(r)
def fit(obs,epoch,x0,sig=0.1):
    sc=np.array([1,1,1,1e-3,1e-3,1e-3])
    res=least_squares(lambda q:resid(q*sc,epoch,obs)/sig, x0/sc, x_scale='jac',xtol=1e-14,ftol=1e-14,gtol=1e-14)
    J=res.jac/sc; cov=np.linalg.inv(J.T@J)
    return res.x*sc, cov, res.fun*sig
def elements(state,epoch):
    s=K[0,10].compute_and_differentiate(epoch); sun=np.concatenate([s[0]/AU,s[1]/AU])
    r=state[:3]-sun[:3]; v=state[3:]-sun[3:]
    eps=np.radians(23.4392911111); Rm=np.array([[1,0,0],[0,np.cos(eps),np.sin(eps)],[0,-np.sin(eps),np.cos(eps)]])
    r=Rm@r; v=Rm@v; mu=GM[10]
    h=np.cross(r,v); rn=np.linalg.norm(r); ev=np.cross(v,h)/mu-r/rn; e=np.linalg.norm(ev)
    a=1/(2/rn-v@v/mu); i=np.degrees(np.arccos(h[2]/np.linalg.norm(h))); node=np.degrees(np.arctan2(h[0],-h[1]))%360
    return np.array([a,e,i,node,a*(1-e),rn])
def el_err(state,cov,epoch):
    e0=elements(state,epoch); J=np.zeros((6,6))
    for k in range(6):
        d=np.zeros(6); d[k]=1e-6 if k<3 else 1e-9
        J[:,k]=(elements(state+d,epoch)-elements(state-d,epoch))/(2*np.linalg.norm(d))
    return e0, np.sqrt(np.diag(J@cov@J.T))
