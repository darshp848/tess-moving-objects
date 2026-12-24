"""Own check of the predicted places: Runge-Kutta of 4th order with fixed steps, planets and Earth from the analytic series in astropy (no DE440 file), own masses, own observer place. eph.py is used only for comparison."""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=['/home/user/tess-moving-objects/results/archive/check_css','/home/user/tess-moving-objects/tools/archive']
import numpy as np, json, warnings; warnings.filterwarnings("ignore")
from astropy.time import Time; from astropy.utils import iers; iers.conf.auto_download=False; iers.conf.auto_max_age=None
from astropy.coordinates import get_body_barycentric, EarthLocation; import astropy.units as u
OUT='/home/user/tess-moving-objects/results/archive/check_css/'; A='/home/user/tess-moving-objects/results/archive/'
# GM in km^3/s^2 (Sun, Mercury, Venus, Earth+Moon, Mars, Jupiter, Saturn, Uranus, Neptune; rounded published values)
AUK=149597870.7; F=86400.**2/AUK**3
GM={"sun":1.32712440018e11,"mercury":22032.,"venus":324859.,"earth-moon-barycenter":403503.2,"mars":42828.4,"jupiter":126712765.,"saturn":37940585.,"uranus":5794556.,"neptune":6836527.}
def pos(b,t): return get_body_barycentric(b,Time(t,format="jd",scale="tdb"),ephemeris="builtin").xyz.to_value(u.au).T
def track(S,t0,t1,h=2.):
    """places and speeds on a grid from t0 to t1"""
    n=int(np.ceil(abs(t1-t0)/h)); h=(t1-t0)/n; tg=t0+np.arange(2*n+1)*h/2; P=np.stack([pos(b,tg) for b in GM]); m=np.array(list(GM.values()))*F
    def acc(x,k): d=P[:,k]-x; return (m[:,None]*d/(d*d).sum(1)[:,None]**1.5).sum(0)
    x,v=np.array(S[:3],float),np.array(S[3:],float); X=[x];V=[v]
    for i in range(n):
        a1=acc(x,2*i);x2=x+h/2*v;v2=v+h/2*a1;a2=acc(x2,2*i+1);x3=x+h/2*v2;v3=v+h/2*a2;a3=acc(x3,2*i+1);x4=x+h*v3;v4=v+h*a3;a4=acc(x4,2*i+2)
        x=x+h/6*(v+2*v2+2*v3+v4); v=v+h/6*(a1+2*a2+2*a3+a4); X.append(x);V.append(v)
    return t0+np.arange(n+1)*h,np.array(X),np.array(V)
def sky2(T,jdutc):
    tg,X,V=T; t=Time(jdutc,format="jd",scale="utc"); tb=t.tdb.jd; loc=EarthLocation.from_geodetic(-110.78872*u.deg,32.44278*u.deg,2790*u.m); ob=pos("earth",tb)+loc.get_gcrs_posvel(t)[0].xyz.to_value(u.au).T
    def at(q):
        k=np.array([np.argmin(abs(tg-z)) for z in q]); d=(q-tg[k])[:,None]; sun=np.array([pos("sun",z) for z in tg[k]]).reshape(-1,3); r=X[k]-sun; a=-GM["sun"]*F*r/(r*r).sum(1)[:,None]**1.5; return X[k]+V[k]*d+a*d*d/2
    lt=np.full(len(tb),.2)
    for _ in range(4): d=at(tb-lt)-ob; D=np.linalg.norm(d,axis=1); lt=D*AUK/299792.458/86400
    return np.degrees(np.arctan2(d[:,1],d[:,0]))%360,np.degrees(np.arcsin(d[:,2]/D)),D
if __name__=="__main__":
    import eph; res={}
    # test of the own integrator: half the step, and there and back
    d=json.load(open(A+"a13_orbit.json")); e=d["epoch"]; a_=track(d["state"],e,e+2200); b_=track(d["state"],e,e+2200,1.); c_=track(np.r_[a_[1][-1],a_[2][-1]],e+2200,e); q=206265/37.
    print("own integrator over 2200 d: step 2 d against 1 d %.1e arcsec, there and back %.1e arcsec"%(np.linalg.norm(a_[1][-1]-b_[1][-1])*q,np.linalg.norm(c_[1][-1]-np.array(d["state"][:3]))*q))
    rd="round5" if "a4" in sys.argv else "round6" if "peak3" in sys.argv else "round4"
    for o,cat in ((("a4","a4_catch.json"),) if rd=="round5" else (("peak3","peak3_catch.json"),) if rd=="round6" else (("a13","a13_catch.json"),("a5","a5_catch.json"))):
        P=json.load(open(OUT+f"{rd}_plan_{o}.json"))["nights"]; from round3 import images; I=images(o); res[o]={}
        for orb in sorted({r["orb"] for r in P}):
            d=json.load(open(A+orb)); K=[r for r in P if r["orb"]==orb]; j=np.array([I[(r["night"],r["field"])][0]["jd_mid"] for r in K]); lo,hi=j.min()-5,j.max()+5; ra,de=np.zeros(len(j)),np.zeros(len(j))
            for w,b in ((j>=d["epoch"],hi),(j<d["epoch"],lo)):   # first version ran the backward pass also when every night is after the epoch, and extrapolated
                a=d["epoch"]
                if w.any(): ra[w],de[w],_=sky2(track(d["state"],a,b),j[w])
            f=eph.integrate(np.array([d["state"]]),d["epoch"],lo,hi); r0,d0=eph.sky(f,j,"G96"); dx=(ra-r0[0])*np.cos(np.radians(de))*3600; dy=(de-d0[0])*3600
            for r,x,y in zip(K,dx,dy): res[o][r["night"]]=[round(float(x),3),round(float(y),3)]
            print(o,orb,"own minus eph.py, arcsec E and N:",{r["night"]:(round(float(x),3),round(float(y),3)) for r,x,y in zip(K,dx,dy)},"largest %.3f"%np.hypot(dx,dy).max())
    json.dump(res,open(OUT+f"{rd}_places_check.json","w"),indent=1)
