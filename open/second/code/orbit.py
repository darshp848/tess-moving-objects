"""Own orbit fit: Sun and planets of DE440s as point masses, light time, observer on Cerro Tololo.
usage: orbit.py de440s.bsp measured.json object out.json"""
import sys,json,numpy as np,warnings
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from scipy.stats import chi2 as X2
from astropy.time import Time
from astropy.coordinates import EarthLocation
from astropy.utils import iers
import astropy.units as u
warnings.filterwarnings("ignore"); iers.conf.auto_download=False; iers.conf.auto_max_age=None; iers.conf.iers_degraded_accuracy="warn"
AU=149597870.7; CL=299792.458*86400/AU; GS=0.01720209895**2
GMk=dict(sun=132712440041.279,me=22031.868551,ve=324858.592,em=403503.235625,ma=42828.375816,ju=126712764.1,sa=37940584.8418,ur=5794556.4,ne=6836527.10058)
ID=dict(sun=10,me=1,ve=2,em=3,ma=4,ju=5,sa=6,ur=7,ne=8); GM={k:v*86400**2/AU**3 for k,v in GMk.items()}
K=SPK.open(sys.argv[1]); seg={k:K[0,i] for k,i in ID.items()}
def P(k,t): return seg[k].compute(t)[:3]/AU
LOC=EarthLocation.from_geodetic(-70.80649*u.deg,-30.16606*u.deg,2220*u.m)
def observer(mjd):
    t=Time(mjd,format="mjd",scale="utc"); jd=t.tdb.jd; g=LOC.get_gcrs_posvel(t)[0].xyz.to_value(u.au)
    return jd,(K[0,3].compute(jd)+K[3,399].compute(jd))/AU+g
# planet places on a 1-day table (years 2017 to 2025), four-point interpolation
# Mercury is added to the Sun; Venus, Earth+Moon and Mars are kept as bodies.
BOD=["sun","ve","em","ma","ju","sa","ur","ne"]; GMV=np.array([GM[k] for k in BOD]); GMV[0]+=GM["me"]; T0,STEP,NT=2458000.5,1.,3000
_tt=T0+STEP*np.arange(NT); TAB=np.stack([seg[k].compute(_tt)[:3].T/AU for k in BOD],1)
def bodies(t):
    x=(t-T0)/STEP; i=int(x); f=x-i; return TAB[i-1]*(-f*(f-1)*(f-2)/6)+TAB[i]*((f+1)*(f-1)*(f-2)/2)+TAB[i+1]*(-(f+1)*f*(f-2)/2)+TAB[i+2]*((f+1)*f*(f-1)/6)
def acc(t,y):
    d=bodies(t)-y[:3]; r2=(d*d).sum(1); a=(GMV/(r2*np.sqrt(r2)))@d
    return np.array([y[3],y[4],y[5],a[0],a[1],a[2]])
def prop(s,t0,ts):
    # ends of the arc only; dense output between steps
    lo,hi=min(ts.min()-.8,t0),max(ts.max()+.1,t0); out=[]
    for e in(lo,hi): out.append(solve_ivp(acc,(t0,e),s,method="DOP853",rtol=1e-10,atol=1e-13,dense_output=True).sol if e!=t0 else None)
    return lambda t:out[0](t) if t<t0 else out[1](t)
E_=np.radians(84381.448/3600); ROT=np.array([[1,0,0],[0,np.cos(E_),np.sin(E_)],[0,-np.sin(E_),np.cos(E_)]])
class Fit:
    def __init__(s,O,t0=None):
        s.O=O; s.ra=np.radians([o["ra"] for o in O]); s.de=np.radians([o["dec"] for o in O]); s.e=np.array([o["err_as"] for o in O])
        q=[observer(o["mid_mjd_utc"]) for o in O]; s.t=np.array([v[0] for v in q]); s.obs=np.array([v[1] for v in q]); s.t0=t0 or float(np.round(s.t.mean()))
        k=np.argmin(abs(s.t-s.t0)); s.r0,s.d0=s.ra[k],s.de[k]; s.o0=observer(s.t0-2400000.5)[1]
        c,S=np.cos,np.sin; s.n=np.array([c(s.d0)*c(s.r0),c(s.d0)*S(s.r0),S(s.d0)]); s.a=np.array([-S(s.r0),c(s.r0),0]); s.b=np.cross(s.n,s.a)
    # parameters: tangent offsets (1e-4 rad), rates, 1/distance, radial rate over distance
    def state(s,p):
        g=p[4]; rho=1/g; x=s.o0+rho*(s.n+p[0]*s.a+p[1]*s.b); v=rho*(p[2]*s.a+p[3]*s.b+p[5]*s.n); return np.r_[x,v]
    def place(s,p,t,obs):
        f=prop(s.state(p),s.t0,np.asarray(t)); out=[]
        for ti,o in zip(t,obs):
            lt=0
            for _ in range(4): d=f(ti-lt)[:3]-o; lt=np.linalg.norm(d)/CL
            out.append((np.arctan2(d[1],d[0])%(2*np.pi),np.arcsin(d[2]/np.linalg.norm(d))))
        return np.array(out)
    def res(s,p,sel=slice(None)):
        q=s.place(p,s.t[sel],s.obs[sel]); dr=(s.ra[sel]-q[:,0]+np.pi)%(2*np.pi)-np.pi
        return np.c_[dr*np.cos(s.de[sel]),s.de[sel]-q[:,1]]*206264.806
    # bound prior is only used to steer starts, not in the final chi-square
    def fit(s,g0,sel=slice(None),fixg=False,p0=None,prior=False):
        sc=np.array([1e-4,1e-4,1e-6,1e-6,1e-4,1e-6]); 
        if p0 is None: # start: orbit at rest seen from the Sun, straight line fit at this distance
            p0=np.array([0,0,0,0,g0,0.]); x=s.o0+s.n/g0; h=x-P("sun",s.t0); r=np.linalg.norm(h); u_=np.cross(ROT[2],h/r); v=u_/np.linalg.norm(u_)*np.sqrt(GS/r)
            p0[2],p0[3],p0[5]=g0*(v@s.a),g0*(v@s.b),g0*(v@s.n)   # start on a circular prograde orbit
            k=[0,1,2,3]
        else: k=[]
        idx=[0,1,2,3,5] if fixg else list(range(6))
        def run(idx,p,nf):
            def f(z):
                q=p.copy(); q[idx]=z*sc[idx]
                if q[4]<=1e-3: return np.full(2*len(s.t[sel])+(1 if prior else 0),1e4)
                r=(s.res(q,sel)/s.e[sel]).ravel()
                if prior: v2=np.dot(*(2*[s.state(q)[3:]])); r=np.r_[r,q[5]/(np.sqrt(2*GS*q[4]**3))]
                return r
            z=least_squares(f,p[idx]/sc[idx],method="trf",x_scale="jac",max_nfev=nf,diff_step=1e-6 if 0 else None); q=p.copy(); q[idx]=z.x*sc[idx]; return q,z
        p=p0
        if k: p,_=run(k,p,12)
        p,z=run(idx,p,60); J=z.jac/sc[idx]; C=np.linalg.pinv(J.T@J); return p,float(2*z.cost),C,idx
    def elements(s,p):
        y=s.state(p); sun=np.r_[P("sun",s.t0),(seg["sun"].compute_and_differentiate(s.t0)[1][:3]/AU)]; r=ROT@(y[:3]-sun[:3]); v=ROT@(y[3:]-sun[3:]); mu=GM["sun"]
        h=np.cross(r,v); R=np.linalg.norm(r); ev=np.cross(v,h)/mu-r/R; e=np.linalg.norm(ev); a=1/(2/R-v@v/mu); i=np.degrees(np.arccos(h[2]/np.linalg.norm(h))); n=np.array([-h[1],h[0],0]); Om=np.degrees(np.arctan2(n[1],n[0]))%360
        nh=n/np.linalg.norm(n); w=np.degrees(np.arctan2(np.dot(np.cross(nh,ev),h/np.linalg.norm(h)),nh@ev))%360
        nu=np.arctan2(np.dot(np.cross(ev,r),h/np.linalg.norm(h)),ev@r); 
        if e<1: EE=2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(nu/2)); M=EE-e*np.sin(EE); tp=s.t0-M/np.sqrt(mu/a**3)
        else: M=tp=np.nan
        return dict(a=a,e=e,i=i,node=Om,peri=w,M=np.degrees(M)%360,q=a*(1-e),Tp_jd=tp,r_helio=R,dist=1/p[4])
    def elerr(s,p,C):
        E0=s.elements(p); J={k:[] for k in E0}
        for j in range(6):
            h=max(np.sqrt(C[j,j])*.05,1e-12); q=p.copy(); q[j]+=h; q2=p.copy(); q2[j]-=h; A,B=s.elements(q),s.elements(q2)
            for k in E0: J[k].append((A[k]-B[k])/2/h)
        return {k:(float(E0[k]),float(np.sqrt(np.array(J[k])@C@np.array(J[k])))) for k in E0}
def summarize(O,log=print):
    F=Fit(O); best=None; starts=[]
    for d in(2.5,5,10,15,20,30,40,60,90):
        try: p,_,_,_=F.fit(1/d,prior=True); p,c,C,_=F.fit(None,p0=p)
        except Exception as x: log("start",d,"failed",x); continue
        starts.append((d,round(c,1),round(1/p[4],3))); log("start",starts[-1])
        if best is None or c<best[1]: best=(p,c,C)
    p,c,C=best; nd=2*len(O)-6; r=F.res(p); el=F.elerr(p,C); out=dict(epoch_jd_tdb=F.t0,n=len(O),chi2=round(c,2),dof=nd,chance=float(X2.sf(c,nd)),starts=starts,elements={k:[round(v,7),round(s,7)] for k,(v,s) in el.items()},residuals=[dict(name=o["name"],band=o["band"],dra=round(float(a),3),ddec=round(float(b),3),err=o["err_as"]) for o,(a,b) in zip(O,r)])
    nights={}
    for k,o in enumerate(O): nights.setdefault(int(o["mid_mjd_utc"]-.1),[]).append(k)
    out["leave_one_night"]=[]
    if len(nights)>3:
        for m,ks in nights.items():
            sel=np.array([k for k in range(len(O)) if k not in ks]); q,cc,CC,_=F.fit(None,sel=sel,p0=p.copy()); rr=F.res(q,np.array(ks)); JJ=[]
            for j in range(6):
                h=np.sqrt(CC[j,j])*.1+1e-13; a=q.copy(); a[j]+=h; b=q.copy(); b[j]-=h; JJ.append((F.res(a,np.array(ks))-F.res(b,np.array(ks))).ravel()/2/h)
            JJ=np.array(JJ).T; V=JJ@CC@JJ.T; V2=V+np.diag((F.e[ks]**2).ravel()); v=rr.ravel(); e=F.elements(q)
            out["leave_one_night"].append(dict(night_mjd=m,n=len(ks),miss_ra=round(float(rr[0,0]),2),miss_dec=round(float(rr[0,1]),2),pred_err=[round(float(np.sqrt(V[0,0])),2),round(float(np.sqrt(V[1,1])),2)],chi2=round(float(v@np.linalg.solve(V2,v)),2),dof=len(v),chance=float(X2.sf(v@np.linalg.solve(V2,v),len(v))),a=round(e["a"],3),q=round(e["q"],3)))
            log(out["leave_one_night"][-1])
    out["fixed_distance_chi2"]=[]
    for d in(1.5,2,2.5,3,3.5,4,5,6,8):
        try: q,cc,_,_=F.fit(1/d,fixg=True); out["fixed_distance_chi2"].append((d,round(cc,0))); log("fixed",d,round(cc,0))
        except Exception as x: log(d,x)
    return F,p,C,out
if __name__=="__main__":
    O=[o for o in json.load(open(sys.argv[2]))["measurements"] if o["object"]==sys.argv[3] and o.get("use",True)]
    O.sort(key=lambda o:o["mid_mjd_utc"]); F,p,C,out=summarize(O,lambda *a:print(*a,flush=True)); out["object"]=sys.argv[3]; json.dump(out,open(sys.argv[4],"w"),indent=1); print(json.dumps({k:out[k] for k in("chi2","dof","chance","elements","residuals")},indent=0))
