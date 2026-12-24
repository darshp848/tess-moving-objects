"""Orbit program of A11. Barycentric ICRF state; Sun, planets, Moon and Pluto from DE440s; light time by iteration; observer on the ground
from the MPC parallax constants. Many orbits are carried in one integration, so the derivatives of the fit come from one run."""
import numpy as np,astropy.units as U
from jplephem.spk import SPK; from scipy.integrate import solve_ivp
from astropy.time import Time; from astropy.coordinates import EarthLocation; from astropy.utils import iers
iers.conf.auto_download=False; iers.conf.auto_max_age=None
S='/tmp/claude-0/-home-user-tess-moving-objects/9f1c2d28-8160-5fbe-9d25-ed8c7c040e80/scratchpad/'
K=SPK.open(S+'shared/de440s.bsp'); AU=149597870.7; C=299792.458*86400/AU
G={k:v*86400**2/AU**3 for k,v in {10:132712440041.27942,1:22031.868551,2:324858.592,3:403503.235502,4:42828.375816,5:126712764.1,6:37940584.8418,7:5794556.4,8:6836527.10058,9:975.5}.items()}
OBS={'W84':(289.193580,.865572,-.499793),'G96':(249.21128,.845111,.533614),'500':None}
def body(k,t): return K[0,k].compute(t)/AU
def earth(t): return (K[0,3].compute(t)+K[3,399].compute(t))/AU
def site(mjd,code='W84'):
    T=Time(np.atleast_1d(mjd),format='mjd',scale='utc'); jd=T.tdb.jd; P=earth(jd).T
    if OBS[code]:
        L,c,s=OBS[code]; L=np.radians(L); R=6378.137; P=P+EarthLocation.from_geocentric(R*c*np.cos(L)*U.km,R*c*np.sin(L)*U.km,R*s*U.km).get_gcrs_posvel(T)[0].xyz.to_value(U.au).T
    return jd,P
def rhs(t,y):
    y=y.reshape(-1,6); a=np.zeros((len(y),3))
    for k,g in G.items(): d=body(k,t)-y[:,:3]; a+=g*d/((d*d).sum(1)**1.5)[:,None]
    return np.c_[y[:,3:],a].ravel()
def places(X,jd,P,t0,full=False):
    """X (n,6) -> RA, Dec in degrees, each (n, times)"""
    X=np.atleast_2d(X); n=len(X); go=lambda e:solve_ivp(rhs,(t0,e),X.ravel(),method='DOP853',rtol=1e-12,atol=1e-14,dense_output=True).sol
    F=go(max(jd.max(),t0)+2); B=go(min(jd.min(),t0)-2); o=np.zeros((n,len(jd),3)); st=lambda t:(F if t>=t0 else B)(t).reshape(n,6)
    for j,(t,q) in enumerate(zip(jd,P)):
        lt=np.linalg.norm(st(t)[:,:3]-q,axis=1)/C; y=st(t-lt.mean())
        for _ in range(3):
            s=y[:,:3]+y[:,3:]*(lt.mean()-lt)[:,None]; d=s-q; r=np.linalg.norm(d,axis=1); lt=r/C
        o[:,j]=np.c_[np.degrees(np.arctan2(d[:,1],d[:,0]))%360,np.degrees(np.arcsin(d[:,2]/r)),r]
    return o
def el(x,t):
    e=np.radians(84381.448/3600); R=np.array([[1,0,0],[0,np.cos(e),np.sin(e)],[0,-np.sin(e),np.cos(e)]]); a,b=K[0,10].compute_and_differentiate(t); m=G[10]
    r=R@(x[:3]-a/AU); w=R@(x[3:]-b/AU); n=np.linalg.norm(r); a=1/(2/n-w@w/m); h=np.cross(r,w); E=np.cross(w,h)/m-r/n; ec=np.linalg.norm(E); N=np.array([-h[1],h[0],0]); Q=np.cross(h,N)
    M0=np.arctan2(r@w/np.sqrt(m*abs(a)),1-n/a); M=np.degrees(M0-ec*np.sin(M0))
    return dict(a=a,e=ec,i=np.degrees(np.arccos(h[2]/np.linalg.norm(h))),q=a*(1-ec),node=np.degrees(np.arctan2(N[1],N[0]))%360,peri=np.degrees(np.arctan2(E@Q/np.linalg.norm(Q),E@N/np.linalg.norm(N)))%360,M=(M+180)%360-180,r=n)
def fit(x,t0,jd,P,ra,de,sE,sN,prior=None,n=25):
    """Gauss-Newton with step control. prior: function(x)->residuals (weak pulls), used only if given."""
    cd=np.cos(np.radians(de)); h=np.array([1e-4]*3+[1e-7]*3); lam=1e-3
    def res(o): return np.r_[(((ra-o[:,0]+180)%360)-180)*cd*3600/sE,(de-o[:,1])*3600/sN]
    def allr(X):
        O=places(X,jd,P,t0); return [np.r_[res(o),prior(z)] if prior else res(o) for o,z in zip(O,np.atleast_2d(X))]
    for it in range(n):
        R=allr(np.vstack([x]+[x+h*np.eye(6)[i] for i in range(6)]+[x-h*np.eye(6)[i] for i in range(6)])); r=R[0]; J=np.array([(R[1+i]-R[7+i])/(2*h[i]) for i in range(6)]).T; D=1/np.array([1e-1]*3+[1e-4]*3)
        A=J.T@J; g=J.T@r; sc=1/np.sqrt(np.diag(A)); As=A*np.outer(sc,sc); lams=[0,lam,lam*30,lam*1000]; T=np.array([x-sc*np.linalg.solve(As+l*np.eye(6),sc*g) for l in lams]); Q=[q@q for q in allr(T)]; k=int(np.nanargmin(Q)); d=r@r-Q[k]
        if d>0: x=T[k]
        if d<1e-7: break
    Cv=np.outer(sc,sc)*np.linalg.pinv(As,rcond=1e-15); return x,Cv,r,float(r@r)
