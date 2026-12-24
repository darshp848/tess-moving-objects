"""Orbit of the reported places. Sun, 8 planets, Pluto and Moon (DE440s, point masses), DOP853, light time, W84 from the MPC parallax constants.
orbit.py test  = same program on a known Centaur (Horizons places as input). orbit.py = A24."""
import sys,json,os,numpy as np,astropy.units as U,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code'); import fetch as ft
from jplephem.spk import SPK; from scipy.integrate import solve_ivp; from scipy.optimize import least_squares
from astropy.time import Time; from astropy.coordinates import EarthLocation
W=os.path.normpath(ft.D+'../../a24')+'/'; S=SPK.open(ft.D+'../de440s.bsp'); AU=149597870.7; c=299792.458*86400/AU; T0=2458339.5
GMk={10:132712440041.27942,1:22031.868551,2:324858.592,399:398600.435507,301:4902.800118,4:42828.375816,5:126712764.1,6:37940584.8418,7:5794556.4,8:6836527.10058,9:975.5}; GM={k:v*86400**2/AU**3 for k,v in GMk.items()}
def pos(k,t): return (S[0,3].compute(t)+S[3,k].compute(t))/AU if k in(399,301) else S[0,k].compute(t)/AU
def rhs(t,y):
    a=np.zeros(3)
    for k,g in GM.items(): d=pos(k,t)-y[:3]; a+=g*d/(d@d)**1.5
    return np.r_[y[3:],a]
LON,RC,RS=np.radians(289.193580),0.865572,-0.499793; RE=6378.137
LOC=EarthLocation.from_geocentric(RE*RC*np.cos(LON)*U.km,RE*RC*np.sin(LON)*U.km,RE*RS*U.km)
def setup(mjd): T=Time(np.atleast_1d(mjd),format='mjd',scale='utc'); jd=T.tdb.jd; return jd,np.array([pos(399,j)+LOC.get_gcrs_posvel(t)[0].xyz.to_value(U.au) for j,t in zip(jd,T)])
def pred(x,jd,OB):
    go=lambda e:solve_ivp(rhs,(T0,e),x,method='DOP853',rtol=1e-11,atol=1e-13,dense_output=True).sol
    F=go(max(jd.max(),T0)+1); B=go(min(jd.min(),T0)-2); o=[]
    for t,q in zip(jd,OB):
        lt=.1
        for _ in range(4): s=(F if t-lt>=T0 else B)(t-lt)[:3]; d=s-q; r=np.sqrt(d@d); lt=r/c
        o.append((np.degrees(np.arctan2(d[1],d[0]))%360,np.degrees(np.arcsin(d[2]/r)),r,np.linalg.norm(s-pos(10,t-lt))))
    return np.array(o)
def el(x,t=T0):
    e=np.radians(84381.448/3600); R=np.array([[1,0,0],[0,np.cos(e),np.sin(e)],[0,-np.sin(e),np.cos(e)]]); a,b=S[0,10].compute_and_differentiate(t); s,v,mu=a/AU,b/AU,GM[10]
    r=R@(x[:3]-s); w=R@(x[3:]-v); n=np.linalg.norm(r); a=1/(2/n-w@w/mu); h=np.cross(r,w); E=np.cross(w,h)/mu-r/n; ec=np.linalg.norm(E); N=np.array([-h[1],h[0],0]); Q=np.cross(h,N); M0=np.arctan2(r@w/np.sqrt(mu*a),1-n/a); M=np.degrees(M0-ec*np.sin(M0)); P=2*np.pi*np.sqrt(a**3/mu)
    return dict(a=a,e=ec,i=np.degrees(np.arccos(h[2]/np.linalg.norm(h))),node=np.degrees(np.arctan2(N[1],N[0]))%360,peri=np.degrees(np.arctan2(E@Q/np.linalg.norm(Q),E@N/np.linalg.norm(N)))%360,M=M%360,q=a*(1-ec),Tp_jd=t-((M+180)%360-180)/360*P,r=n)
def fit(x0,jd,OB,ra,de,sE,sN):
    cd=np.cos(np.radians(de)); 
    def g(x): p=pred(x,jd,OB); return np.r_[((ra-p[:,0]+180)%360-180)*cd*3600/sE,(de-p[:,1])*3600/sN]
    q=least_squares(g,x0,x_scale=[1e-3]*3+[1e-6]*3,xtol=1e-13,ftol=1e-10,diff_step=1e-6); C=np.linalg.inv(q.jac.T@q.jac); return q.x,C,q.fun,2*q.cost
def elerr(x,C,n=300): Z=[el(z) for z in np.random.default_rng(1).multivariate_normal(x,C,n)]; return {k:float(np.std([z[k] for z in Z])) for k in Z[0]}

def hz_test():
    import requests
    R=json.load(open(W+'places.json'))['positions']; mj=np.array([r['mid'] for r in R]); jd,OB=setup(mj); out=[]
    H0={'User-Agent':'python-astro-client/1.0'}; rows=[]
    for k in range(0,len(mj),20):
        p=dict(format='json',OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",CSV_FORMAT="'YES'",COMMAND="'10199;'",EPHEM_TYPE="'OBSERVER'",CENTER="'W84@399'",QUANTITIES="'1'",TLIST="'"+"' '".join('%.9f'%(m+2400000.5) for m in mj[k:k+20])+"'",ANG_FORMAT="'DEG'",EXTRA_PREC="'YES'")
        s=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=p,timeout=60,headers=H0).json()['result']; rows+=[l.split(',') for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
    ra,de=np.array([[float(r[3]),float(r[4])] for r in rows]).T
    p=dict(format='json',OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",CSV_FORMAT="'YES'",COMMAND="'10199;'",EPHEM_TYPE="'ELEMENTS'",CENTER="'500@10'",TLIST=f"'{T0}'",OUT_UNITS="'AU-D'",REF_PLANE="'ECLIPTIC'",REF_SYSTEM="'ICRF'")
    s=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=p,timeout=60,headers=H0).json()['result'].split('$$SOE')[1].split('$$EOE')[0].strip().split(',')
    p.update(EPHEM_TYPE="'VECTORS'",CENTER="'500@0'",REF_PLANE="'FRAME'",VEC_TABLE="'2'"); v=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=p,timeout=60,headers=H0).json()['result'].split('$$SOE')[1].split('$$EOE')[0].strip().split(','); x0=np.array([float(q) for q in v[2:8]])
    sg=np.array([.06]*len(mj)); x,C,r,c2=fit(x0+np.r_[.02,-.02,.02,1e-5,-1e-5,1e-5],jd,OB,ra,de,sg,sg); E=el(x); res=dict(object='(10199) Chariklo',n=len(mj),rms_arcsec=float(np.sqrt(np.mean((r*.06)**2))),max_arcsec=float(abs(r*.06).max()),mine={k:E[k] for k in('a','e','i','node','peri','M','q')},jpl=dict(e=float(s[2]),q=float(s[3]),i=float(s[4]),node=float(s[5]),peri=float(s[6]),M=float(s[9]),a=float(s[11]))); print(json.dumps(res,indent=1)); json.dump(res,open(W+'orbit_test.json','w'),indent=1)
if __name__=='__main__' and sys.argv[1:]==['test']: hz_test()
