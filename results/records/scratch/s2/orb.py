import sys,json,pickle,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known
from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as U
from astropy.utils import iers; iers.conf.auto_download=False; iers.conf.auto_max_age=None
W='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/s2/'
C=known.CLIGHT; GM=known.GMS
SITE=dict(cfht=(-155.4689,19.8253,4204),decam=(-70.8065,-30.1690,2207),ps1=(-156.2569,20.7082,3055),ztf=(-116.863,33.356,1712),skymapper=(149.0614,-31.2733,1165),geo=None)
def earth(jd): return known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU
def obs(mjd,site):
    if site=='tess':  # mjd is spacecraft TDB as BTJD
        return mjd+2457000,known.tess(2)(mjd)
    t=Time(mjd,format='mjd',scale='utc'); jd=t.tdb.jd; l=SITE[site]; o=earth(jd)
    if l: o=o+EarthLocation.from_geodetic(l[0]*U.deg,l[1]*U.deg,l[2]*U.m).get_gcrs_posvel(t)[0].xyz.to_value(U.au)
    return jd,o
k=[r for r in json.load(open(W+'known.json'))['fwd'] if r['id']=='fwd x1545 y1356'][0]['track']
tb=np.array(k['btjd']); u=known.sky2unit(np.array(k['ra']),np.array(k['dec'])).T
ts=tb.copy()
for _ in range(3): ts=tb-(known.tess(2)(ts)*u).sum(1)/C
TR=[(t,r,d,4.,'tess') for t,r,d in zip(ts,k['ra'],k['dec'])]
T0=float(ts[4]); J0=T0+2457000; R0=known.tess(2)(T0); V0=known.tess(2)(T0,1); n0=u[4]
e0=np.cross([0,0,1.],n0); e0/=np.linalg.norm(e0); q0=np.cross(n0,e0)
def state(p):
    """p (n,6): a,b (rad), da,db (rad/day), ln delta, vr/delta -> barycentric state when light left"""
    d=np.exp(p[:,4:5]); w=n0+p[:,:1]*e0+p[:,1:2]*q0; return R0+d*w,V0+d*(p[:,2:3]*e0+p[:,3:4]*q0+p[:,5:6]*w)
def orbits(p,lo,hi,h=2.):
    X,V=state(p); jd=J0-np.linalg.norm(X-R0,axis=1)/C; return orbit.Orbits(np.c_[X,V],jd,min(lo,jd.min())-20,max(hi,jd.max())+20,h=h)
def sky(p,ep,h=2.):
    j=[e[0] for e in ep]; O=orbits(p,min(j),max(j),h); return np.array([known.unit2sky(O.seen(a,b)[0]) for a,b in ep])
def helio(p):
    X,V=state(p); s,sv=known.sun_state(J0); return X-s[0],V-sv[0]
def el(p): return orbit.elements(*helio(p))
def res(p,D,ep,h=2.):
    s=sky(p,ep,h); ra,de,sg=[np.array([d[i] for d in D]) for i in (1,2,3)]; c=np.cos(np.radians(de))
    return np.concatenate([((s[:,0]-ra[:,None]+180)%360-180)*c[:,None]*3600/sg[:,None],(s[:,1]-de[:,None])*3600/sg[:,None]])
SC=np.array([2e-5,2e-5,3e-7,3e-7,.05,1e-5])
def fit(D,x0,it=30,h=2.,fix=None):
    ep=[obs(d[0],d[4]) for d in D]; x=np.array(x0,float); lam=1e-3; r=res(x[None],D,ep,h)[:,0]; f=np.array([i for i in range(6) if i not in (fix or [])])
    for _ in range(it):
        S=SC*1e-2; J=(res(x+np.eye(6)[f]*S,D,ep,h)-r[:,None])/1e-2; A=J.T@J; g=J.T@r; ok=False
        for _ in range(10):
            y=x.copy(); y[f]-=np.linalg.solve(A+lam*np.diag(np.diag(A)),g)*SC[f]; ry=res(y[None],D,ep,h)[:,0]
            if ry@ry<r@r: ok=r@r-ry@ry>1e-6*(r@r); x,r,lam=y,ry,lam/10; break
            lam*=8
        if not ok: break
    J=(res(x+np.eye(6)[f]*S,D,ep,h)-r[:,None])/1e-2; Cv=np.zeros((6,6)); Cv[np.ix_(f,f)]=np.linalg.inv(J.T@J)*np.outer(SC[f],SC[f]); m=len(D); return x,Cv,r[:m],r[m:],float(r@r)
def show(p):
    e=el(p); return {k:'%.4f +- %.4f'%(np.median(v),np.std(v)) for k,v in e.items()}
