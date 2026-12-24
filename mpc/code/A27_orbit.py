"""A27 orbit from the reported positions only. usage: orbit.py [test]"""
import sys,json,numpy as np; R='./'; sys.path.insert(0,R); import orb
from scipy.stats import chi2 as C2
CFHT=(360-155.46891,0.941717,0.337240)   # replaced below by the MPC line of T14
def site(mjd,stn):
    """barycentric observer from MPC parallax constants (geocentric cylinder, earth radius 6378.137 km), TDB JD"""
    from astropy.coordinates import EarthLocation; import astropy.units as u; from astropy.time import Time
    lon,rc,rs={'W84':(289.19358,0.865572,-0.499793),'T14':(204.53109,0.941717,0.337240)}[stn]; a=6378.137; L=np.radians(lon)
    t=Time(np.atleast_1d(mjd),format='mjd',scale='utc'); loc=EarthLocation.from_geocentric(a*rc*np.cos(L)*u.km,a*rc*np.sin(L)*u.km,a*rs*u.km); p,_=loc.get_gcrs_posvel(t); jd=t.tdb.jd; return (orb.earth(jd).T+p.xyz.to_value(u.au).T),jd
class Fit2(orb.Fit):
    """separate errors per axis"""
    def __init__(s,rows,jd0):
        o=[]
        for m,ra,de,e1,e2,stn in rows: p,jd=site(m,stn); o.append((jd[0],p[0],ra,de,1.))
        super().__init__(o,jd0); s.e1=np.array([r[3] for r in rows]); s.e2=np.array([r[4] for r in rows])
    def res(s,XX):
        _,dx,dy=super().res(XX); return np.concatenate([dx/s.e1,dy/s.e2],1),dx,dy
JD0=2458395.5
def fit(rows,X=None):
    F=Fit2(rows,JD0)
    if X is None: F.best(dists=(25,32,40,50))
    else: F.solve(X)
    return F
def miss(F,rows):
    """residuals and combined sigma of rows not in the fit"""
    G=Fit2(rows,JD0); G.X=F.X; r,dx,dy=G.res(F.X); sc=np.array([1e-4]*3+[1e-7]*3); XX=np.vstack([F.X]+[F.X+sc[k]*np.eye(6)[k] for k in range(6)]); q=G.res(XX); Jx=(q[1][1:]-q[1][0])/sc[:,None]; Jy=(q[2][1:]-q[2][0])/sc[:,None]
    J=np.concatenate([Jx,Jy],1).T; V=J@F.cov@J.T; E=np.diag(np.r_[G.e1**2,G.e2**2]); d=np.r_[dx[0],dy[0]]; n=len(rows)
    w=1/np.r_[G.e1**2,G.e2**2]; A=np.zeros((2*n,2)); A[:n,0]=1; A[n:,1]=1; P=np.linalg.inv(A.T@(w[:,None]*A))@(A.T*w); m=P@d; Vm=P@(V+E)@P.T; c=float(m@np.linalg.solve(Vm,m))
    return dict(dra=-dx[0],ddec=-dy[0],mean=[float(-m[0]),float(-m[1])],sig=[float(np.sqrt(Vm[0,0])),float(np.sqrt(Vm[1,1]))],chi2=c,equiv_sigma=float(np.sqrt(c)))
def el(F):
    e0=orb.elements(F.X,JD0); rng=np.random.default_rng(1); S=[orb.elements(x,JD0) for x in rng.multivariate_normal(F.X,F.cov,400)]; return e0,{k:float(np.std([s[k] for s in S])) for k in e0}
