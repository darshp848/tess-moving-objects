"""Reviewer's own orbit code. Barycentric ICRF, au, days (TDB). Sun + 8 planet systems + Pluto from DE440s."""
import numpy as np, warnings
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
warnings.filterwarnings('ignore')
K=SPK.open('/home/user/tess_cache/known/de440s.bsp')
AU=149597870.7; C=299792.458*86400/AU
GM={10:1.3271244004127942e11,1:2.2031868551400003e4,2:3.2485859200000000e5,3:4.0350323562548019e5,4:4.2828375815756102e4,
    5:1.2671276409999998e8,6:3.7940584841799997e7,7:5.7945563999999985e6,8:6.8365271005803989e6,9:9.7550000000000000e2}
GM={k:v*86400**2/AU**3 for k,v in GM.items()}
def body(k,jd): return K[0,k].compute(jd)/AU
def earth(jd): return (K[0,3].compute(jd)+K[3,399].compute(jd))/AU
def rhs(t,y):
    a=np.zeros(3)
    for k,g in GM.items():
        d=body(k,t)-y[:3]; a+=g*d/np.dot(d,d)**1.5
    return np.r_[y[3:],a]
def prop(s,t0,ts):
    """dense solutions forward and back from t0 covering ts"""
    ts=np.atleast_1d(ts); out=np.zeros((len(ts),6))
    for sgn in (1,-1):
        m=(ts-t0)*sgn>=0 if sgn==1 else (ts-t0)<0
        if not m.any(): continue
        te=ts[m].max() if sgn==1 else ts[m].min()
        if te==t0: out[m]=s; continue
        so=solve_ivp(rhs,(t0,te+sgn*2),s,method='DOP853',rtol=1e-11,atol=1e-13,dense_output=True)
        out[m]=so.sol(ts[m]).T
    return out
class Prop:
    def __init__(s,st,t0,lo,hi):
        s.t0=t0; s.f=solve_ivp(rhs,(t0,hi+3),st,method='DOP853',rtol=1e-11,atol=1e-13,dense_output=True).sol if hi>t0 else None
        s.b=solve_ivp(rhs,(t0,lo-3),st,method='DOP853',rtol=1e-11,atol=1e-13,dense_output=True).sol if lo<t0 else None
    def __call__(s,t):
        t=np.atleast_1d(t); o=np.zeros((len(t),3)); m=t>=s.t0
        if m.any(): o[m]=s.f(t[m])[:3].T
        if (~m).any(): o[~m]=s.b(t[~m])[:3].T
        return o
SITES={'W84':EarthLocation.of_site('ctio') if False else EarthLocation.from_geodetic(-70.8065*u.deg,-30.1691*u.deg,2207*u.m),
       'I41':EarthLocation.from_geodetic(-116.8597*u.deg,33.3573*u.deg,1668*u.m),
       'V00':EarthLocation.from_geodetic(-111.6004*u.deg,31.9629*u.deg,2071*u.m),
       '500':None}
_T={}
def tess_pos(jd):
    """barycentric TESS from cached Horizons tables (tess_sNNNN.npy: BTJD, x, y, z)"""
    import glob
    if 'a' not in _T:
        A=np.concatenate([np.load(f) for f in sorted(glob.glob('/home/user/tess_cache/known/tess_s0*.npy'))]); A=A[np.unique(A[:,0],return_index=True)[1]]; _T['a']=A
    A=_T['a']; t=np.atleast_1d(jd)-2457000.0; i=np.searchsorted(A[:,0],t)
    assert (np.abs(A[np.clip(i,0,len(A)-1),0]-t)<0.1).all(),'TESS table gap'
    from scipy.interpolate import CubicSpline
    lo=max(0,i.min()-6); hi=min(len(A),i.max()+6); return CubicSpline(A[lo:hi,0],A[lo:hi,1:])(t)
def obs_pos(mjd_utc,site):
    """returns jd_tdb, barycentric observer position"""
    t=Time(np.atleast_1d(mjd_utc),format='mjd',scale='utc'); jd=t.tdb.jd
    e=np.array([earth(j) for j in jd])
    if site=='500': return jd,e
    if site=='TESS': return jd,tess_pos(jd)
    p,_=SITES[site].get_gcrs_posvel(t); return jd,e+p.xyz.to_value(u.au).T
def radec(P,jd,ob):
    """P: Prop; astrometric ra, dec (deg) with light time"""
    lt=np.zeros(len(jd))
    for _ in range(3):
        d=P(jd-lt)-ob; r=np.linalg.norm(d,axis=1); lt=r/C
    return np.degrees(np.arctan2(d[:,1],d[:,0]))%360,np.degrees(np.arcsin(d[:,2]/r)),r
def resid(st,t0,jd,ob,ra,de,sig):
    P=Prop(st,t0,jd.min(),jd.max()); a,d,_=radec(P,jd,ob)
    return np.r_[((a-ra+180)%360-180)*np.cos(np.radians(de))*3600/sig,(d-de)*3600/sig]
def fit(st0,t0,jd,ob,ra,de,sig):
    sc=np.r_[np.ones(3)*1e-3,np.ones(3)*1e-6]
    f=lambda x: resid(st0+x*sc,t0,jd,ob,ra,de,sig)
    r=least_squares(f,np.zeros(6),method='lm',x_scale=1.0,diff_step=1e-3) if False else least_squares(f,np.zeros(6),method='lm')
    J=r.jac; 
    try: cov=np.linalg.inv(J.T@J)*np.outer(sc,sc)
    except Exception: cov=np.full((6,6),np.nan)
    return st0+r.x*sc,cov,float((r.fun**2).sum()),r.fun
OB=np.radians(84381.448/3600)
def ecl(v): c,s=np.cos(OB),np.sin(OB); return np.array([v[0],c*v[1]+s*v[2],-s*v[1]+c*v[2]])
def elements(st,jd,helio=True):
    """osculating elements, ecliptic J2000; heliocentric (mu Sun) or barycentric (mu Sun+planets)"""
    if helio:
        sun=K[0,10].compute_and_differentiate(jd); r=st[:3]-sun[0]/AU; v=st[3:]-sun[1]/AU; mu=GM[10]
    else: r=st[:3]; v=st[3:]; mu=sum(GM.values())
    r=ecl(r); v=ecl(v); R=np.linalg.norm(r); h=np.cross(r,v); ev=np.cross(v,h)/mu-r/R; e=np.linalg.norm(ev); a=1/(2/R-v@v/mu)
    i=np.degrees(np.arccos(h[2]/np.linalg.norm(h))); n=np.cross([0,0,1],h); node=np.degrees(np.arctan2(n[1],n[0]))%360
    w=np.degrees(np.arccos(np.clip(n@ev/np.linalg.norm(n)/e,-1,1))); w=360-w if ev[2]<0 else w
    nu=np.degrees(np.arccos(np.clip(ev@r/e/R,-1,1))); nu=360-nu if r@v<0 else nu
    E=2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(np.radians(nu)/2)); M=np.degrees(E-e*np.sin(E))%360
    return dict(a=a,e=e,i=i,node=node,peri=w,M=M,q=a*(1-e),r=R)
