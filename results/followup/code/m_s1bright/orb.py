"""Orbit cloud from the single TESS track (or TESS + ground places), and places seen from an observatory.
States: barycentric ICRF, au, au/day, at T0 (object's own time). Sun + 4 giant planets (link.propagate), light time iterated."""
import os, sys, json, numpy as np
D='/home/user/s1bright_data/'; os.environ['LINK_CACHE']=D+'cache'; sys.path.insert(0,D+'code')
import link, ephem
from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
GM,PT,PP,MASS,C=link.GM,link.PT,link.PP,link.MASS,link.C; AS=206264.806
SITE=dict(decam=(-70.8065,-30.1690,2207),skymapper=(149.0614,-31.2733,1165),geo=None)
def unit2sky(U): return np.degrees(np.arctan2(U[...,1],U[...,0]))%360,np.degrees(np.arcsin(U[...,2]/np.linalg.norm(U,axis=-1)))
def obs_ground(mjd,site):
    t=Time(np.atleast_1d(mjd),format='mjd',scale='utc'); jd=t.tdb.jd; o=ephem.earth(jd); s=SITE[site]
    if s: o=o+EarthLocation.from_geodetic(s[0]*u.deg,s[1]*u.deg,s[2]*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au).T
    return jd,o
T0=2457000+1337.; T0=float(np.round(T0-PT[0])+PT[0])
def see(X,jd,ob):
    """X (n,6); returns unit vectors (n,len(jd),3)."""
    out=np.empty((len(X),len(jd),3)); o=np.argsort(jd); inv=np.argsort(o)
    for i,x in enumerate(X):
        lt=np.linalg.norm(x[:3]-ob[0])/C; te=jd[o]-lt; S=link.propagate(x[:3].copy(),x[3:].copy(),T0,te,PT[0],PP,MASS)[inv]; d0=jd-lt
        for k in range(3): Dv=S[:,:3]+((jd-np.linalg.norm(Dv,axis=1)/C-d0)[:,None]*S[:,3:] if k else 0)-ob
        for _ in range(3): Dv=S[:,:3]+(jd-np.linalg.norm(Dv,axis=1)/C-d0)[:,None]*S[:,3:]-ob
        out[i]=Dv/np.linalg.norm(Dv,axis=1)[:,None]
    return out
def sky(X,mjd,site='decam'):
    jd,o=obs_ground(mjd,site); return unit2sky(see(np.atleast_2d(X),jd,o))
E=np.radians(84381.448/3600); R=np.array([[1,0,0],[0,np.cos(E),np.sin(E)],[0,-np.sin(E),np.cos(E)]])
def elements(X,t0=T0):
    k=int(round(t0-PT[0])); s=PP[k,0]; sv=(PP[k+1,0]-PP[k-1,0])/2; X=np.atleast_2d(X); x=(X[:,:3]-s)@R.T; v=(X[:,3:]-sv)@R.T; G=ephem.GM_SUN
    r=np.linalg.norm(x,axis=1); h=np.cross(x,v); hh=np.linalg.norm(h,axis=1); a=1/(2/r-(v*v).sum(1)/G); ev=np.cross(v,h)/G-x/r[:,None]; e=np.linalg.norm(ev,axis=1); inc=np.degrees(np.arccos(h[:,2]/hh)); node=np.degrees(np.arctan2(h[:,0],-h[:,1]))%360
    n=np.c_[np.cos(np.radians(node)),np.sin(np.radians(node)),0*node]; w=np.degrees(np.arctan2((np.cross(n,ev)*h).sum(1)/hh,(n*ev).sum(1)))%360; f=np.degrees(np.arctan2((np.cross(ev,x)*h).sum(1)/hh,(ev*x).sum(1)))%360
    return dict(a=a,e=e,i=inc,node=node,peri=w,q=hh**2/G/(1+e),r=r,f=f)
class Fit:
    """data: list of (jd, observer xyz, ra, dec, sigma arcsec). Parameters: tangent offsets, rates at T0, 1/rho, rhodot/rho."""
    def __init__(s,jd,ob,ra,de,sg):
        s.jd,s.ob,s.ra,s.de,s.sg=[np.asarray(v,float) for v in (jd,ob,ra,de,sg)]; j=np.argmin(abs(s.jd-T0)); s.F=link.frame_at(s.ra[j],s.de[j]); s.o0=ephem.tess([T0])[0]
    def state(s,p):
        p=np.atleast_2d(p); w=p[:,:1]*s.F[0]+p[:,1:2]*s.F[1]+s.F[2]; rho=1/p[:,4:5]; return np.c_[s.o0+rho*w,rho*(p[:,2:3]*s.F[0]+p[:,3:4]*s.F[1]+p[:,5:6]*w)]
    def res(s,P):
        r,d=unit2sky(see(s.state(P),s.jd,s.ob)); return np.concatenate([((r-s.ra+180)%360-180)*np.cos(np.radians(s.de))*3600/s.sg,(d-s.de)*3600/s.sg],1)
    def vfrac(s,P):
        X=s.state(P); k=int(round(T0-PT[0])); x=X[:,:3]-PP[k,0]; v=X[:,3:]-(PP[k+1,0]-PP[k-1,0])/2; return (v*v).sum(1)*np.linalg.norm(x,axis=1)/(2*GM)
    def lm(s,p,it=30,prior=0.):
        st=np.array([1e-6,1e-6,1e-7,1e-7,1e-5,1e-7]); lam=1e-3; f=lambda P:np.c_[s.res(P),np.atleast_2d(P)[:,5:6]*prior]; r=f(p)[0]; c=r@r
        for _ in range(it):
            J=((f(p+np.diag(st))-r)/st[:,None]).T; A=J.T@J; g=J.T@r
            for _ in range(8):
                q=p-np.linalg.solve(A+lam*np.diag(np.diag(A)),g)
                if .005<q[4]<1:
                    rq=f(q)[0]
                    if rq@rq<c: dc=c-rq@rq; p,r,c,lam=q,rq,rq@rq,lam/10; break
                lam*=6
            else: break
            if dc<1e-6: break
        J=((f(p+np.diag(st))-r)/st[:,None]).T; return p,c,np.linalg.pinv(J.T@J)
def track(sig=3.):
    """TESS places at 9 times over the first 0.83 of the sector (on the CCD). BTJD of the images is barycentric; changed to spacecraft time."""
    j=json.load(open(D+'out/track.json')); k=np.where(np.array(j['px'])[:,0]>0)[0]; k=k[np.linspace(0,len(k)-1,9).round().astype(int)]; g,ra,de=[np.array(j[q])[k] for q in ('btjd','ra','dec')]
    jd=g+2457000; n=link.unit(ra,de); jd=jd-(ephem.tess(jd)*n).sum(1)/C; return jd,ephem.tess(jd),ra,de,np.full(9,sig)
def cloud(F,p0,n=600,vmax=1.05,seed=1,widen=1.):
    """Draws with a flat prior in velocity: distance and radial speed on a grid, other four solved, weight exp(-chi2/2) * rho^2 volume."""
    rng=np.random.default_rng(seed); g0=p0[4]; N=n*12; out=[]; w=[]; lo,hi=cloud.lim; G=1/rng.uniform(lo,hi,N); fr=rng.uniform(-1.03,1.03,N); st=np.array([1e-6,1e-6,1e-7,1e-7]); 
    r0=F.res(p0)[0]; J=np.array([(F.res(p0+np.eye(6)[k]*st[k])[0]-r0)/st[k] for k in range(4)]).T; A=J.T@J; Ai=np.linalg.inv(A); L=np.linalg.cholesky(Ai)
    P=np.zeros((N,6)); P[:]=p0; P[:,4]=G; P[:,5]=fr*np.sqrt(2*GM*G)*G
    for _ in range(3): P[:,:4]-=F.res(P)@J@Ai.T
    r=F.res(P); c=(r*r).sum(1); P[:,:4]+=(rng.normal(size=(N,4))@L.T)*widen; vf=F.vfrac(P); W=np.exp(-(c-c.min())/2)*(vf<vmax**2)*G**-2; k=rng.choice(N,n,p=W/W.sum()); print('effective draws',W.sum()**2/(W*W).sum(),'best chi2',c.min()); return P[k]
cloud.lim=(8.,18.)
