"""Reviewer's own orbit code. Barycentric ICRF n-body (Sun + 8 planet systems as point masses, DE440s places),
light time, observer on the ground. Written without reading the worker's orbit code."""
import numpy as np, warnings
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import EarthLocation
from astropy.utils import iers
import astropy.units as u
iers.conf.auto_download=False; iers.conf.auto_max_age=None; warnings.filterwarnings('ignore')
K=SPK.open('/home/user/data/jpl/de440s.bsp'); AU=149597870.7; CL=299792.458*86400/AU
# GM in au^3/day^2 (DE440 values, km^3/s^2 converted)
GMK={10:132712440041.279419,1:22031.868551,2:324858.592,3:403503.235625,4:42828.375816,5:126712764.1,6:37940584.8418,7:5794556.4,8:6836527.10058}
GM={k:v*86400**2/AU**3 for k,v in GMK.items()}
def body(k,jd): return K[0,k].compute(jd)/AU
def acc(t,s):
    r=s[:3]; a=np.zeros(3)
    for k,g in GM.items():
        d=r-body(k,t); a-=g*d/np.linalg.norm(d)**3
    return np.r_[s[3:],a]
def integ(s0,jd0,jds):
    """dense solution covering jds"""
    lo,hi=min(jds.min(),jd0)-2,max(jds.max(),jd0)+2; S=[]
    for end in (lo,hi):
        S.append(solve_ivp(acc,(jd0,end),s0,method='DOP853',rtol=1e-11,atol=1e-13,dense_output=True,max_step=40.).sol)
    return lambda t: np.where(t<jd0,S[0](t),S[1](t))
LOC={'decam':EarthLocation.of_site('ctio') if False else EarthLocation.from_geodetic(-70.8065*u.deg,-30.1691*u.deg,2207*u.m),'ztf':EarthLocation.from_geodetic(-116.8597*u.deg,33.3573*u.deg,1668*u.m),
     'ps1':EarthLocation.from_geodetic(-156.2571*u.deg,20.7083*u.deg,3048*u.m),'cfht':EarthLocation.from_geodetic(-155.4688*u.deg,19.8253*u.deg,4204*u.m),'geo':None}
def obs_pos(mjd_utc,site):
    t=Time(mjd_utc,format='mjd',scale='utc'); jd=t.tdb.jd; e=np.array([body(3,j)+K[3,399].compute(j)/AU for j in np.atleast_1d(jd)]).T
    if LOC[site] is not None:
        p,_=LOC[site].get_gcrs_posvel(t); e=e+p.xyz.to_value(u.au).reshape(3,-1)
    return np.atleast_1d(jd),e
def predict(s0,jd0,mjd_utc,site='decam',sol=None):
    mjd_utc=np.atleast_1d(np.asarray(mjd_utc,float)); jd,e=obs_pos(mjd_utc,site if isinstance(site,str) else 'geo')
    if not isinstance(site,str):
        for s in set(site):
            m=np.array(site)==s; e[:,m]=obs_pos(mjd_utc[m],s)[1]
    sol=sol or integ(s0,jd0,jd-0.4); lt=np.zeros(len(jd))
    for _ in range(3):
        p=sol(jd-lt)[:3]-e; d=np.linalg.norm(p,axis=0); lt=d/CL
    ra=np.degrees(np.arctan2(p[1],p[0]))%360; de=np.degrees(np.arcsin(p[2]/d)); return ra,de,d
def resid(s,jd0,mjd,ra,de,sig,site):
    r,d,_=predict(s,jd0,mjd,site); return np.r_[(r-ra)*np.cos(np.radians(de))*3600/sig,(d-de)*3600/sig]
def fit(s0,jd0,mjd,ra,de,sig,site='decam'):
    mjd,ra,de,sig=map(np.asarray,(mjd,ra,de,sig)); sc=np.r_[np.ones(3)*1e-3,np.ones(3)*1e-6]
    f=lambda x: resid(s0+x*sc,jd0,mjd,ra,de,sig,site)
    o=least_squares(f,np.zeros(6),x_scale=1.,diff_step=1e-3,xtol=1e-12,ftol=1e-12)
    J=o.jac; cov=np.linalg.pinv(J.T@J)*np.outer(sc,sc); return s0+o.x*sc,cov,float((o.fun**2).sum()),o.fun
def elements(s,jd,helio=True):
    """osculating elements, J2000 ecliptic; heliocentric or barycentric"""
    if helio:
        h=1e-3; sun=body(10,jd); vs=(body(10,jd+h)-body(10,jd-h))/(2*h); r=s[:3]-sun; v=s[3:]-vs; mu=GM[10]
    else: r,v=s[:3],s[3:]; mu=sum(GM.values())
    eps=np.radians(84381.448/3600); R=np.array([[1,0,0],[0,np.cos(eps),np.sin(eps)],[0,-np.sin(eps),np.cos(eps)]]); r=R@r; v=R@v
    rn=np.linalg.norm(r); hv=np.cross(r,v); ev=np.cross(v,hv)/mu-r/rn; e=np.linalg.norm(ev); a=1/(2/rn-v@v/mu); i=np.degrees(np.arccos(hv[2]/np.linalg.norm(hv)))
    n=np.cross([0,0,1],hv); node=np.degrees(np.arctan2(n[1],n[0]))%360; nn=np.linalg.norm(n); w=np.degrees(np.arccos(np.clip(n@ev/nn/e,-1,1)));
    if ev[2]<0: w=360-w
    nu=np.arccos(np.clip(ev@r/e/rn,-1,1)); 
    if r@v<0: nu=2*np.pi-nu
    E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2)); M=np.degrees(E-e*np.sin(E))%360
    return dict(a=a,e=e,i=i,node=node,peri=w,M=M,q=a*(1-e),r=rn)
