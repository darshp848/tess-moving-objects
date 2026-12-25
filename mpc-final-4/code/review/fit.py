# Reviewer's own orbit fit. No code shared with splits.py.
import numpy as np, json, sys, itertools
from numba import njit
from jplephem.spk import SPK
from astropy.time import Time
from astropy.utils import iers
iers.conf.auto_download=False; iers.conf.iers_degraded_accuracy='warn'
from astropy.coordinates import EarthLocation
import astropy.units as u
from scipy.stats import chi2 as chi2dist
S=sys.argv[1]
AU=149597870.7; DAY=86400.; C=299792.458*DAY/AU
k=DAY**2/AU**3
GMS=(1.32712440041279419e11+22031.868551+324858.592+403503.235625+42828.375816)*k
GMP=np.array([126712764.1,37940584.84,5794556.4,6836527.1])*k
GMSUN=1.32712440041279419e11*k
ker=SPK.open(S+'/cache/de440s.bsp')
STN={'W84':(289.19358,0.865572,-0.499793),'X11':(289.59604,0.909953,-0.414324)}
rows=[]
for l in open('TMOA35.psv'):
    if l.startswith('|TMOA35'):
        f=l.rstrip('\n').split('|'); rows.append(dict(id=f[2],stn=f[4],t=f[5],ra=float(f[6]),dec=float(f[7]),sra=float(f[8]),sdec=float(f[9])))
rows.sort(key=lambda r:r['t'])
T=Time([r['t'].rstrip('Z') for r in rows],scale='utc')
tdb=T.tdb.jd
def earth(jd):
    return (ker[0,3].compute(jd)+ker[3,399].compute(jd))/AU
obs=np.zeros((len(rows),3))
Re=6378.137
for i,r in enumerate(rows):
    lon,rc,rs=STN[r['stn']]
    x=rc*Re*np.cos(np.radians(lon)); y=rc*Re*np.sin(np.radians(lon)); z=rs*Re
    loc=EarthLocation.from_geocentric(x*u.km,y*u.km,z*u.km)
    g,_=loc.get_gcrs_posvel(T[i])
    obs[i]=earth(tdb[i])+g.xyz.to_value(u.au)
ra=np.radians([r['ra'] for r in rows]); dec=np.radians([r['dec'] for r in rows])
sra=np.array([r['sra'] for r in rows]); sdec=np.array([r['sdec'] for r in rows])
# grid
H=2.0
t0=float(np.floor(tdb.min())-30.5); N=int((tdb.max()-t0)/H)+10
tg=t0+0.5*H*np.arange(2*N+1)
def body(c,jd): return ker[0,c].compute(jd).T/AU
PS=body(10,tg); PP=np.stack([body(c,tg) for c in (5,6,7,8)])
# sun with inner planets lumped at the Sun (error far below 1 mas beyond 5 au)
@njit(cache=True)
def acc(x,j,PS,PP,GMS,GMP):
    d=PS[j]-x; r=np.sqrt(d[0]**2+d[1]**2+d[2]**2); a=GMS*d/r**3
    for p in range(4):
        d=PP[p,j]-x; r=np.sqrt(d[0]**2+d[1]**2+d[2]**2); a+=GMP[p]*d/r**3
    return a
@njit(cache=True)
def integ(s0,N,H,PS,PP,GMS,GMP):
    out=np.zeros((N+1,6)); out[0]=s0; x=s0[:3].copy(); v=s0[3:].copy()
    for n in range(N):
        j=2*n
        k1v=acc(x,j,PS,PP,GMS,GMP); k1x=v
        k2v=acc(x+0.5*H*k1x,j+1,PS,PP,GMS,GMP); k2x=v+0.5*H*k1v
        k3v=acc(x+0.5*H*k2x,j+1,PS,PP,GMS,GMP); k3x=v+0.5*H*k2v
        k4v=acc(x+H*k3x,j+2,PS,PP,GMS,GMP); k4x=v+H*k3v
        x=x+H/6*(k1x+2*k2x+2*k3x+k4x); v=v+H/6*(k1v+2*k2v+2*k3v+k4v)
        out[n+1,:3]=x; out[n+1,3:]=v
    return out
def pos_at(tr,t):
    n=int((t-t0)/H); s=(t-(t0+n*H))/H
    p0,v0=tr[n,:3],tr[n,3:]*H; p1,v1=tr[n+1,:3],tr[n+1,3:]*H
    return (2*s**3-3*s**2+1)*p0+(s**3-2*s**2+s)*v0+(-2*s**3+3*s**2)*p1+(s**3-s**2)*v1
def predict(s0,idx=None):
    tr=integ(np.asarray(s0,float),N,H,PS,PP,GMS,GMP)
    idx=range(len(rows)) if idx is None else idx
    out=[]
    for i in idx:
        lt=0.
        for _ in range(4):
            d=pos_at(tr,tdb[i]-lt)-obs[i]; rho=np.linalg.norm(d); lt=rho/C
        out.append((np.arctan2(d[1],d[0])%(2*np.pi),np.arcsin(d[2]/rho)))
    return np.array(out),tr
def resid(s0,idx,RA,DEC):
    p,_=predict(s0,idx)
    dra=((RA[idx]-p[:,0]+np.pi)%(2*np.pi)-np.pi)*np.cos(DEC[idx])*206264.806
    dde=(DEC[idx]-p[:,1])*206264.806
    return dra,dde
STEP=np.array([1e-5]*3+[1e-8]*3)
def wres(s0,idx,RA,DEC):
    a,b=resid(s0,idx,RA,DEC); return np.concatenate([a/sra[idx],b/sdec[idx]])
def jac(s0,idx,RA,DEC):
    J=np.zeros((2*len(idx),6))
    for kx in range(6):
        d=np.zeros(6); d[kx]=STEP[kx]
        J[:,kx]=(wres(s0+d,idx,RA,DEC)-wres(s0-d,idx,RA,DEC))/(2*STEP[kx])
    return J
def fit(s0,idx,RA=None,DEC=None,maxit=30):
    RA=ra if RA is None else RA; DEC=dec if DEC is None else DEC
    idx=np.asarray(idx); s=np.array(s0,float); lam=0.
    r=wres(s,idx,RA,DEC); c=r@r; ok=False
    for it in range(maxit):
        J=jac(s,idx,RA,DEC); sc=np.sqrt((J**2).sum(0)); Js=J/sc
        A=Js.T@Js; g=Js.T@r
        for tr_ in range(8):
            try: dx=-np.linalg.solve(A+lam*np.eye(6),g)/sc
            except np.linalg.LinAlgError: lam=max(lam*10,1e-6); continue
            r2=wres(s+dx,idx,RA,DEC); c2=r2@r2
            if np.isfinite(c2) and c2<=c*(1+1e-12): break
            lam=max(lam*10,1e-6)
        else: break
        dc=c-c2; s=s+dx; r=r2; c=c2; lam/=10 if lam>1e-9 else 1
        if dc<1e-7 and it>1: ok=True; break
    J=jac(s,idx,RA,DEC)
    try: cov=np.linalg.inv(J.T@J)
    except Exception: cov=np.full((6,6),np.nan); ok=False
    return s,c,cov,ok
def start(rho,i1,i2):
    def P(i): return obs[i]+rho*np.array([np.cos(dec[i])*np.cos(ra[i]),np.cos(dec[i])*np.sin(ra[i]),np.sin(dec[i])])
    v=(P(i2)-P(i1))/(tdb[i2]-tdb[i1]); p=P(i1)-v*(tdb[i1]-t0)
    return np.concatenate([p,v])
def best_fit(idx):
    best=None
    for rho in (8,15,22,30,40,55,80):
        try:
            s,c,cov,ok=fit(start(rho,idx[0],idx[-1]),idx)
        except Exception as e: continue
        if np.isfinite(c) and (best is None or c<best[1]): best=(s,c,cov,ok,rho)
    return best
EPS=np.radians(84381.448/3600)
def elements(tr,t):
    n=int(round((t-t0)/H)); st=tr[n]; sun=PS[2*n]
    vs=(PS[2*n+1]-PS[2*n-1])/H if n>0 else (PS[1]-PS[0])/(H/2)
    x=st[:3]-sun; v=st[3:]-vs
    R=np.array([[1,0,0],[0,np.cos(EPS),np.sin(EPS)],[0,-np.sin(EPS),np.cos(EPS)]]); x=R@x; v=R@v
    mu=GMSUN; r=np.linalg.norm(x); h=np.cross(x,v); e_=np.cross(v,h)/mu-x/r; e=np.linalg.norm(e_)
    a=1/(2/r-v@v/mu); inc=np.degrees(np.arccos(h[2]/np.linalg.norm(h))); nv=np.cross([0,0,1],h)
    node=np.degrees(np.arctan2(nv[1],nv[0]))%360
    w=np.degrees(np.arccos(np.clip(nv@e_/np.linalg.norm(nv)/e,-1,1)));
    if e_[2]<0: w=360-w
    nu=np.arccos(np.clip(e_@x/e/r,-1,1));
    if x@v<0: nu=2*np.pi-nu
    if e<1:
        E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2)); M=np.degrees(E-e*np.sin(E))%360
    else: M=np.nan
    return dict(a=a,e=e,i=inc,node=node,peri=w,M=M,q=a*(1-e),r=r,epoch_jd_tdb=t0+n*H)
def helio_r(tr,t):
    n=int(round((t-t0)/H)); return np.linalg.norm(tr[n,:3]-PS[2*n])
nights=[r['t'][:10] for r in rows]
