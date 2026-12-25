"""Own orbit program for the second look: DE440s, Sun + 8 planets (Earth-Moon as one mass),
Sun relativity term, DOP853 fixed steps with quintic interpolation, Levenberg-Marquardt."""
import numpy as np, os, erfa
from numba import njit, prange
from jplephem.spk import SPK
from scipy.integrate._ivp import dop853_coefficients as dc
HERE=os.path.dirname(os.path.abspath(__file__)); DL=os.environ.get('DL',HERE+'/../dl')
AU=149597870.700; C=299792.458*86400/AU; AS=180/np.pi*3600; J2=2451545.0
GMK=[132712440041.279,22031.868551,324858.592,403503.235625,42828.375816,126712764.1,37940584.8418,5794556.4,6836527.10058]
GM=np.array(GMK)*86400**2/AU**3
T0=2415020.5; T1=2464330.5; EDT=0.25
def _tab():
    f=HERE+'/tab.npz'
    if os.path.exists(f):
        z=np.load(f); return z['b'],z['e']
    k=SPK.open(DL+'/jpl/de440s.bsp')
    t=np.arange(T0,T1+.1,1.0); b=np.zeros((len(t),9,6))
    for i,n in enumerate([10,1,2,3,4,5,6,7,8]):
        p,v=k[0,n].compute_and_differentiate(t); b[:,i,:3]=p.T/AU; b[:,i,3:]=v.T/AU
    t=np.arange(T0,T1+.1,EDT); p,v=k[0,3].compute_and_differentiate(t); q,w=k[3,399].compute_and_differentiate(t)
    e=np.hstack([(p+q).T/AU,(v+w).T/AU]); np.savez(f,b=b,e=e); return b,e
BT,ET=_tab()
A=np.ascontiguousarray(dc.A[:12,:12]); B=np.ascontiguousarray(dc.B); CC=np.ascontiguousarray(dc.C[:12])

@njit(cache=True)
def herm(tab,x,h,out):
    i=int(np.floor(x)); 
    if i<0: i=0
    if i>tab.shape[0]-2: i=tab.shape[0]-2
    s=x-i; s2=s*s; s3=s2*s
    a=2*s3-3*s2+1; b=(s3-2*s2+s)*h; c=-2*s3+3*s2; d=(s3-s2)*h
    for k in range(3): out[k]=a*tab[i,k]+b*tab[i,3+k]+c*tab[i+1,k]+d*tab[i+1,3+k]
@njit(cache=True)
def accel(t,y,BT,GM,T0,a):
    x=t-T0; i=int(np.floor(x)); s=x-i; s2=s*s; s3=s2*s
    c0=2*s3-3*s2+1; c1=s3-2*s2+s; c2=-2*s3+3*s2; c3=s3-s2
    a[0]=a[1]=a[2]=0.
    for b in range(9):
        r2=0.; d0=BT[i,b,0]*c0+BT[i,b,3]*c1+BT[i+1,b,0]*c2+BT[i+1,b,3]*c3-y[0]
        d1=BT[i,b,1]*c0+BT[i,b,4]*c1+BT[i+1,b,1]*c2+BT[i+1,b,4]*c3-y[1]
        d2=BT[i,b,2]*c0+BT[i,b,5]*c1+BT[i+1,b,2]*c2+BT[i+1,b,5]*c3-y[2]
        r2=d0*d0+d1*d1+d2*d2; r=np.sqrt(r2); f=GM[b]/(r2*r)
        a[0]+=f*d0; a[1]+=f*d1; a[2]+=f*d2
        if b==0:
            vx=y[3]-BT[i,0,3]; vy=y[4]-BT[i,0,4]; vz=y[5]-BT[i,0,5]
            v2=vx*vx+vy*vy+vz*vz; rv=-(d0*vx+d1*vy+d2*vz); g=GM[0]/(173.1446326742403**2*r2*r)
            q=4*GM[0]/r-v2
            a[0]+=g*(-q*d0+4*rv*vx); a[1]+=g*(-q*d1+4*rv*vy); a[2]+=g*(-q*d2+4*rv*vz)
@njit(cache=True)
def propagate(y0,ep,h,n,BT,GM,T0,A,B,CC):
    """nodes ep + i*h, i=0..n; returns pos,vel,acc at the nodes"""
    out=np.zeros((n+1,9)); y=y0.copy(); K=np.zeros((12,6)); a=np.zeros(3); w=np.zeros(6)
    for i in range(n+1):
        t=ep+i*h; accel(t,y,BT,GM,T0,a); out[i,:6]=y; out[i,6:]=a
        if i==n: break
        K[0,:3]=y[3:]; K[0,3:]=a
        for s in range(1,12):
            for k in range(6):
                q=0.
                for j in range(s): q+=A[s,j]*K[j,k]
                w[k]=y[k]+h*q
            accel(t+CC[s]*h,w,BT,GM,T0,a); K[s,:3]=w[3:]; K[s,3:]=a
        for k in range(6):
            q=0.
            for j in range(12): q+=B[j]*K[j,k]
            y[k]+=h*q
    return out
@njit(cache=True)
def quint(tab,x,h,p):
    """position from pos,vel,acc nodes; x in units of step"""
    n=tab.shape[0]; i=int(np.floor(x)); i=max(0,min(n-2,i)); s=x-i
    s2=s*s; s3=s2*s; s4=s3*s; s5=s4*s
    a0=1-10*s3+15*s4-6*s5; b0=(s-6*s3+8*s4-3*s5)*h; c0=(0.5*s2-1.5*s3+1.5*s4-0.5*s5)*h*h
    a1=10*s3-15*s4+6*s5; b1=(-4*s3+7*s4-3*s5)*h; c1=(0.5*s3-s4+0.5*s5)*h*h
    for k in range(3): p[k]=a0*tab[i,k]+b0*tab[i,3+k]+c0*tab[i,6+k]+a1*tab[i+1,k]+b1*tab[i+1,3+k]+c1*tab[i+1,6+k]
class Traj:
    """forward and backward pieces joined in one node table, t0 + i*h"""
    def __init__(s,y,ep,tmin,tmax,h=4.0):
        y=np.array(y,float); nb=max(1,int(np.ceil((ep-tmin)/h))+1); nf=max(1,int(np.ceil((tmax-ep)/h))+1)
        b=propagate(y,ep,-h,nb,BT,GM,T0,A,B,CC); f=propagate(y,ep,h,nf,BT,GM,T0,A,B,CC)
        s.tab=np.vstack([b[::-1],f[1:]]); s.t0=ep-nb*h; s.h=h
    def pos(s,t):
        t=np.atleast_1d(t); return posmany(s.tab,s.t0,s.h,t)
@njit(cache=True)
def posmany(tab,t0,h,t):
    o=np.zeros((len(t),3))
    for i in range(len(t)): quint(tab,(t[i]-t0)/h,h,o[i])
    return o
@njit(cache=True)
def radec(tab,t0,h,t,obs,sun):
    o=np.zeros((len(t),2)); p=np.zeros(3); d=np.zeros(3)
    for i in range(len(t)):
        lt=0.
        for _ in range(4):
            quint(tab,(t[i]-lt-t0)/h,h,p)
            for k in range(3): d[k]=p[k]-obs[i,k]
            r=np.sqrt(d[0]**2+d[1]**2+d[2]**2); lt=r/173.1446326742403
        # light bending by the Sun, finite distance
        e=obs[i]-sun[i]; q=p-sun[i]; er=np.sqrt((e**2).sum()); qr=np.sqrt((q**2).sum()); u=d/r; e=e/er; q=q/qr
        g=2*0.0002959122082856/(173.1446326742403**2*er); den=1+(q*e).sum()
        if den>1e-3: u=u+g/den*((u*q).sum()*e-(e*u).sum()*q)
        o[i,0]=np.arctan2(u[1],u[0]); o[i,1]=np.arctan2(u[2],np.sqrt(u[0]**2+u[1]**2))
    return o
# ---- time and places on Earth
def utc2tt(jd):
    jd=np.atleast_1d(np.asarray(jd,float)); m=jd-2400000.5
    L=[(41317,10),(41499,11),(41683,12),(42048,13),(42413,14),(42778,15),(43144,16),(43509,17),(43874,18),(44239,19),(44786,20),(45151,21),(45516,22),(46247,23),(47161,24),(47892,25),(48257,26),(48804,27),(49169,28),(49534,29),(50083,30),(50630,31),(51179,32),(53736,33),(54832,34),(56109,35),(57204,36),(57754,37)]
    off=np.interp(m,[33282,36934,38761,40587,41317],[29.2,33.2,35.7,40.2,42.2])
    for a,b in L: off=np.where(m>=a,b+32.184,off)
    return jd+off/86400
SITE={}
for l in open(DL+'/mpc/ObsCodes.html'):
    try: SITE[l[:3]]=(float(l[4:13])*np.pi/180,float(l[13:21]),float(l[21:30]))
    except ValueError: pass
RE=6378.137/AU
def earth(tt):
    o=np.zeros((len(tt),3))
    _e(ET,(tt-T0)/EDT,EDT,o); return o
@njit(cache=True)
def _e(ET,x,h,o):
    for i in range(len(x)): herm(ET,x[i],h,o[i])
def sun(tt):
    o=np.zeros((len(tt),3)); _e(np.ascontiguousarray(BT[:,0]),tt-T0,1.0,o); return o
def observer(jdutc,stn,sat=None):
    """barycentric observer; sat = geocentric xyz au (nan where not given). returns tt,obs,known"""
    tt=utc2tt(jdutc); o=earth(tt); ok=np.ones(len(tt),bool)
    if len(tt)==0: return tt,o,ok
    M=erfa.c2t06a(2400000.5,tt-2400000.5,2400000.5,np.asarray(jdutc)-2400000.5,0,0)
    for i,s in enumerate(stn):
        if sat is not None and np.isfinite(sat[i,0]): o[i]+=sat[i]; continue
        if s not in SITE: ok[i]=s=='500'; continue
        l,c,z=SITE[s]; o[i]+=M[i].T@np.array([c*np.cos(l),c*np.sin(l),z])*RE
    return tt,o,ok
# ---- fit
class Obs:
    def __init__(s,jd,ra,dec,sr,sd,stn,sat=None):
        s.jd=np.asarray(jd,float); s.ra=np.radians(ra); s.dec=np.radians(dec); s.sr=np.asarray(sr,float); s.sd=np.asarray(sd,float); s.stn=list(stn)
        s.sat=np.full((len(s.jd),3),np.nan) if sat is None else np.asarray(sat,float)
        s.tt,s.o,s.ok=observer(s.jd,s.stn,s.sat); s.sun=sun(s.tt); s.n=len(s.jd)
    def sub(s,m):
        q=object.__new__(Obs)
        for k in ('jd','ra','dec','sr','sd','sat','tt','o','ok','sun'): setattr(q,k,getattr(s,k)[m])
        q.stn=list(np.array(s.stn,object)[m]); q.n=len(q.jd); return q
    def __add__(s,b):
        q=object.__new__(Obs)
        for k in ('jd','ra','dec','sr','sd','sat','tt','o','ok','sun'): setattr(q,k,np.concatenate([getattr(s,k),getattr(b,k)]))
        q.stn=s.stn+b.stn; q.n=s.n+b.n; return q
def resid(y,ep,ob,h=4.0):
    T=Traj(y,ep,min(ob.tt.min(),ep)-60,max(ob.tt.max(),ep)+5,h)
    p=radec(T.tab,T.t0,T.h,ob.tt,ob.o,ob.sun)
    dr=(ob.ra-p[:,0]+np.pi)%(2*np.pi)-np.pi
    return np.concatenate([dr*np.cos(ob.dec),ob.dec-p[:,1]])*AS
def jac(y,ep,ob,h,r0):
    J=np.zeros((2*ob.n,6)); rr=np.linalg.norm(y[:3])
    for k in range(6):
        d=1e-6*max(rr,1) if k<3 else 1e-6*np.linalg.norm(y[3:])
        a=y.copy(); a[k]+=d; b=y.copy(); b[k]-=d
        J[:,k]=-(resid(a,ep,ob,h)-resid(b,ep,ob,h))/(2*d)
    return J
def whiten(ob,shared):
    """returns function applying L^-1 for sigma plus a shared error per night and station (arcsec)"""
    w=np.concatenate([1/ob.sr,1/ob.sd])
    if not np.any(shared): return lambda M:(M.T*w).T
    # shared may be an array: one shared error per position (0 = none)
    sh=np.broadcast_to(np.asarray(shared,float),(ob.n,)); key={}
    for i,(j,t) in enumerate(zip(ob.jd,ob.stn)): key.setdefault((int(np.floor(j)),t) if sh[i]>0 else i,[]).append(i)
    bl=[(np.array(v),np.linalg.inv(np.linalg.cholesky(np.diag(1/w[np.array(v)+o]**2)+np.outer(sh[v],sh[v])))) for v in key.values() for o in (0,)]
    b2=[np.linalg.inv(np.linalg.cholesky(np.diag(1/w[ob.n+v]**2)+np.outer(sh[v],sh[v]))) for v,_ in bl]
    def f(M):
        R=np.empty_like(M)
        for (v,L),Q in zip(bl,b2): R[v]=L@M[v]; R[ob.n+v]=Q@M[ob.n+v]
        return R
    return f
def fit(y,ep,ob,h=4.0,shared=0,itmax=40,lam=1e-3,tol=1e-3,rmax=3000.):
    y=np.array(y,float); W=whiten(ob,shared); r=resid(y,ep,ob,h); c=(W(r)**2).sum(); conv=False
    for it in range(itmax):
        J=W(jac(y,ep,ob,h,r)); g=J.T@W(r); H=J.T@J; D=np.sqrt(np.diag(H))+1e-30; Hn=H/np.outer(D,D); good=False
        for _ in range(12):
            try: d=np.linalg.solve(Hn+lam*np.eye(6),g/D)/D
            except np.linalg.LinAlgError: lam=max(lam*10,1e-8); continue
            y1=y+d
            if np.isfinite(y1).all() and 0.01<np.linalg.norm(y1[:3])<rmax and np.linalg.norm(y1[3:])<.2:
                r1=resid(y1,ep,ob,h); c1=(W(r1)**2).sum()
                if np.isfinite(c1) and c1<c+1e-6*max(1,min(c,1)): good=True; break
            lam=max(lam*10,1e-10)
        if not good: conv=lam>1e3 and False; break
        dc_=c-c1; y,r,c=y1,r1,c1; lam=lam/10 if lam>1e-13 else 0
        if abs(dc_)<tol*max(1,c*1e-3) and lam<1e-3: conv=True; break
    J=W(jac(y,ep,ob,h,r)); H=J.T@J; D=np.sqrt(np.diag(H))+1e-30
    cov=np.linalg.pinv(H/np.outer(D,D),rcond=1e-15)/np.outer(D,D)
    # no step lowers it and the predicted gain is below tol: also converged
    if not conv:
        g=J.T@W(r); conv=bool(g@cov@g<max(.05,1e-4*c))
    return dict(y=y,ep=ep,c=c,r=r,cov=cov,conv=conv,it=it)
def grid_start(ob,ep,dists=(3,5,7,10,13,16,20,25,30,37,45,55,70),bind=True):
    """starts: first point + mean motion at trial distances, zero radial speed in the Sun frame"""
    m=np.argsort(ob.jd); a=m[0]; b=m[-1]
    u=lambda i:np.array([np.cos(ob.dec[i])*np.cos(ob.ra[i]),np.cos(ob.dec[i])*np.sin(ob.ra[i]),np.sin(ob.dec[i])])
    out=[]
    for d in dists:
        P=ob.o[a]+d*u(a); Q=ob.o[b]+d*u(b); dt=ob.tt[b]-ob.tt[a]
        v=(Q-P)/dt; rs=P-ob.sun[a]; v-=rs*(v@rs)/(rs@rs); vm=np.sqrt(1.0*GM[0]/np.linalg.norm(rs)); s=np.linalg.norm(v)
        if s>1.3*vm: v*=1.0*vm/s
        out.append((np.concatenate([P,v]),ob.tt[a],d))
    return out
def move(y,ep,ep2,h=4.0):
    n=max(1,int(np.ceil(abs(ep2-ep)/h))); return propagate(np.array(y,float),ep,(ep2-ep)/n,n,BT,GM,T0,A,B,CC)[-1,:6].copy()
EPS=84381.448/AS; RX=np.array([[1,0,0],[0,np.cos(EPS),np.sin(EPS)],[0,-np.sin(EPS),np.cos(EPS)]])
def elements(y,t):
    x=(t-T0); i=int(x); s=np.zeros(3); v=np.zeros(3); herm(np.ascontiguousarray(BT[:,0]),x,1.0,s); v=BT[i,0,3:]*(1-x+i)+BT[i+1,0,3:]*(x-i)
    r=RX@(y[:3]-s); v=RX@(y[3:]-v); mu=GM[0]; R=np.linalg.norm(r); hh=np.cross(r,v); e=np.cross(v,hh)/mu-r/R
    a=1/(2/R-v@v/mu); E=np.linalg.norm(e); return dict(a=a,e=E,i=np.degrees(np.arccos(hh[2]/np.linalg.norm(hh))),node=np.degrees(np.arctan2(hh[0],-hh[1]))%360,q=a*(1-E),r=R)
def from_el(q,e,inc,node,w,T,t):
    """heliocentric ecliptic elements with perihelion time -> barycentric equatorial state at t"""
    mu=GM[0]; dt=t-T; 
    if abs(e-1)<1e-6: e=1+1e-6
    a=q/(1-e); n=np.sqrt(mu/abs(a)**3); M=n*dt
    if e<1:
        M=(M+np.pi)%(2*np.pi)-np.pi; E=M+np.sign(M)*.85*e
        for _ in range(100): E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
        X=a*(np.cos(E)-e); Y=a*np.sqrt(1-e*e)*np.sin(E); k=n*a/(1-e*np.cos(E)); VX=-k*np.sin(E); VY=k*np.sqrt(1-e*e)*np.cos(E)
    else:
        F=np.arcsinh(M/e)
        for _ in range(200): F-=(e*np.sinh(F)-F-M)/(e*np.cosh(F)-1)
        b=-a; X=b*(e-np.cosh(F)); Y=b*np.sqrt(e*e-1)*np.sinh(F); k=n*b/(e*np.cosh(F)-1); VX=-k*np.sinh(F); VY=k*np.sqrt(e*e-1)*np.cosh(F)
    O,w,i=map(np.radians,(node,w,inc))
    P=np.array([np.cos(O)*np.cos(w)-np.sin(O)*np.sin(w)*np.cos(i),np.sin(O)*np.cos(w)+np.cos(O)*np.sin(w)*np.cos(i),np.sin(w)*np.sin(i)])
    Q=np.array([-np.cos(O)*np.sin(w)-np.sin(O)*np.cos(w)*np.cos(i),-np.sin(O)*np.sin(w)+np.cos(O)*np.cos(w)*np.cos(i),np.cos(w)*np.sin(i)])
    x=t-T0; j=int(x); s=np.zeros(3); herm(np.ascontiguousarray(BT[:,0]),x,1.0,s); sv=BT[j,0,3:]*(1-x+j)+BT[j+1,0,3:]*(x-j)
    return np.concatenate([RX.T@(P*X+Q*Y)+s,RX.T@(P*VX+Q*VY)+sv])
def iso(s):
    from datetime import datetime
    d=datetime.fromisoformat(s.strip().replace('Z','')); return 2440587.5+(d-datetime(1970,1,1)).total_seconds()/86400
def read_psv(fn):
    H=None; R=[]
    for l in open(fn,errors='replace'):
        l=l.rstrip('\n')
        if not l or l[0] in '#!': continue
        c=[x.strip() for x in l.split('|')]
        if 'obsTime' in c: H=c; continue
        if H and len(c)>5: R.append(dict(zip(H,c)))
    return R
def psv_obs(R,s=None):
    return Obs([iso(r['obsTime']) for r in R],[float(r['ra']) for r in R],[float(r['dec']) for r in R],[s or float(r['rmsRA']) for r in R],[s or float(r['rmsDec']) for r in R],[r['stn'] for r in R])
