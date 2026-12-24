"""Orbit fit. Sun, 8 planets, Pluto and the Moon from DE440s; observer from the MPC parallax constants of W84 and Earth rotation (astropy, IERS); light time by iteration."""
import json,numpy as np,astropy.units as U
from jplephem.spk import SPK; from scipy.integrate import solve_ivp; from scipy.optimize import least_squares
from astropy.time import Time; from astropy.coordinates import EarthLocation
S=SPK.open('/tmp/claude-0/-home-user-tess-moving-objects/e10fe077-4a75-5228-b0cb-12b4d2989204/scratchpad/wt/linker/work/linkcache/de440s.bsp'); AU=149597870.7; c=299792.458*86400/AU
GMk={10:132712440041.27942,1:22031.868551,2:324858.592,399:398600.435507,301:4902.800118,4:42828.375816,5:126712764.1,6:37940584.8418,7:5794556.4,8:6836527.10058,9:975.5}; GM={k:v*86400**2/AU**3 for k,v in GMk.items()}
def pos(k,t): return (S[0,3].compute(t)+S[3,k].compute(t))/AU if k in(399,301) else S[0,k].compute(t)/AU
def f(t,y):
    a=np.zeros(3)
    for k,g in GM.items(): d=pos(k,t)-y[:3]; a+=g*d/(d@d)**1.5
    return np.r_[y[3:],a]
LON,RC,RS=np.radians(289.193580),0.865572,-0.499793; RE=6378.137
LOC=EarthLocation.from_geocentric(RE*RC*np.cos(LON)*U.km,RE*RC*np.sin(LON)*U.km,RE*RS*U.km)
def setup(mjd):
    T=Time(mjd,format='mjd',scale='utc'); jd=T.tdb.jd; return jd,np.array([pos(399,j)+LOC.get_gcrs_posvel(t)[0].xyz.to_value(U.au) for j,t in zip(jd,T)])
T0=2458941.25
def pred(x,jd,OB):
    def go(e): return solve_ivp(f,(T0,e),x,method='DOP853',rtol=1e-12,atol=1e-14,dense_output=True).sol
    F=go(max(jd.max(),T0)+1); B=go(min(jd.min(),T0)-2); o=[]
    for t,q in zip(jd,OB):
        lt=.24
        for _ in range(4): s=(F if t-lt>=T0 else B)(t-lt)[:3]; d=s-q; r=np.sqrt(d@d); lt=r/c
        o.append((np.degrees(np.arctan2(d[1],d[0]))%360,np.degrees(np.arcsin(d[2]/r)),r))
    return np.array(o)
def el(x,t=T0,bary=False):
    e=np.radians(84381.448/3600); R=np.array([[1,0,0],[0,np.cos(e),np.sin(e)],[0,-np.sin(e),np.cos(e)]])
    if bary: s=v=0; mu=sum(GM.values())
    else: a,b=S[0,10].compute_and_differentiate(t); s,v,mu=a/AU,b/AU,GM[10]
    r=R@(x[:3]-s); w=R@(x[3:]-v); n=np.linalg.norm(r); a=1/(2/n-w@w/mu); h=np.cross(r,w); E=np.cross(w,h)/mu-r/n; ec=np.linalg.norm(E); N=np.array([-h[1],h[0],0]); Q=np.cross(h,N)
    M0=np.arctan2(r@w/np.sqrt(mu*a),1-n/a); M=np.degrees(M0-ec*np.sin(M0)); P=2*np.pi*np.sqrt(a**3/mu)
    return dict(a=a,e=ec,i=np.degrees(np.arccos(h[2]/np.linalg.norm(h))),q=a*(1-ec),node=np.degrees(np.arctan2(N[1],N[0]))%360,peri=np.degrees(np.arctan2(E@Q/np.linalg.norm(Q),E@N/np.linalg.norm(N)))%360,M=(M+180)%360-180,Tp_jd=t-M/360*P,r=n)
def fit(x0,mjd,ra,de,sE,sN):
    jd,OB=setup(mjd); cd=np.cos(np.radians(de)); g=lambda x:(lambda p:np.r_[(ra-p[:,0])*cd*3600/sE,(de-p[:,1])*3600/sN])(pred(x,jd,OB))
    q=least_squares(g,x0,x_scale=[1e-3]*3+[1e-6]*3,xtol=1e-13,ftol=1e-10,diff_step=1e-6); C=np.linalg.inv(q.jac.T@q.jac); return q.x,C,q.fun,2*q.cost
def elerr(x,C,n=300,bary=False):
    Z=[el(z,bary=bary) for z in np.random.default_rng(1).multivariate_normal(x,C,n)]; return {k:float(np.std([z[k] for z in Z])) for k in Z[0]}
if __name__=='__main__':
    V=[o for o in json.load(open('/home/user/tess-moving-objects/results/followup/peak3_astrometry_v2.json'))['observations'] if o['obscode']=='W84']; a=lambda k:np.array([o[k] for o in V]); import time; t=time.time()
    x,C,r,c2=fit(np.load('/home/user/review2/state_b.npy'),a('mjd_mid_utc'),a('ra_deg'),a('dec_deg'),a('sigma_arcsec'),a('sigma_arcsec')); print('v2 positions: chi2 %.2f'%c2,el(x),elerr(x,C),time.time()-t)
