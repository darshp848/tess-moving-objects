"""Orbit paths of A5, A11, A24 (and A6 as a control): Sun, planets, Moon, Pluto from DE440s, light time, geocentre or W84."""
import json,numpy as np
from jplephem.spk import SPK; from scipy.integrate import solve_ivp; from scipy.interpolate import CubicSpline
S='/tmp/claude-0/-home-user-tess-moving-objects/9f1c2d28-8160-5fbe-9d25-ed8c7c040e80/scratchpad/'; K=SPK.open(S+'shared/de440s.bsp'); AU=149597870.7; C=299792.458*86400/AU
GM={k:v*86400**2/AU**3 for k,v in {10:132712440041.27942,1:22031.868551,2:324858.592,399:398600.435507,301:4902.800118,4:42828.375816,5:126712764.1,6:37940584.8418,7:5794556.4,8:6836527.10058,9:975.5}.items()}
def pos(k,t): return (K[0,3].compute(t)+K[3,k].compute(t))/AU if k in(399,301) else K[0,k].compute(t)/AU
def f(t,y):
    a=np.zeros(3)
    for k,g in GM.items(): d=pos(k,t)-y[:3]; a+=g*d/(d@d)**1.5
    return np.r_[y[3:],a]
W=S+'wt/'
def states():
    o={}
    j=json.load(open(W+'archive-hunt/results/archive/a5_orbit_decam.json')); o['A5']=(j['state'],j['epoch'])
    j=json.load(open(W+'archive-hunt/results/archive/a11_orbit_all.json')); o['A11']=(j['state'],j['epoch'])
    j=json.load(open(W+'lead/results/records/review_a24/orb_a24.json')); o['A24']=(j['A']['state'],2458339.5)
    o['A6']=([0.6215121023005419,13.595375262260303,2.968777318560507,-0.005054895775469816,-0.0009110904564253072,0.001269198623241208],2458479.086990625)
    return o
class Path:
    def __init__(s,x,t0,lo=2448000.5,hi=2461450.5,step=2.):
        s.x=np.array(x,float); s.t0=t0; F=solve_ivp(f,(t0,hi+2),s.x,method='DOP853',rtol=1e-11,atol=1e-13,dense_output=True).sol; B=solve_ivp(f,(t0,lo-3),s.x,method='DOP853',rtol=1e-11,atol=1e-13,dense_output=True).sol
        s.at=lambda t:(F if t>=t0 else B)(t)[:3]; T=np.arange(lo,hi,step); U=[]
        for t in T: U.append(s.vec(t,pos(399,t)))
        s.lo,s.hi=lo,hi; s.cs=CubicSpline(T,np.array(U))
    def vec(s,t,ob):
        lt=.1
        for _ in range(4): d=s.at(t-lt)-ob; lt=np.linalg.norm(d)/C
        return d
    def geo(s,t):
        d=s.cs(np.atleast_1d(t)); r=np.linalg.norm(d,axis=1); return np.degrees(np.arctan2(d[:,1],d[:,0]))%360,np.degrees(np.arcsin(d[:,2]/r)),r
def sep(a,d,A,D):
    a,d,A,D=map(np.radians,(a,d,A,D)); return np.degrees(2*np.arcsin(np.sqrt(np.sin((d-D)/2)**2+np.cos(d)*np.cos(D)*np.sin((a-A)/2)**2)))
def elements(x,t):
    e=np.radians(84381.448/3600); R=np.array([[1,0,0],[0,np.cos(e),np.sin(e)],[0,-np.sin(e),np.cos(e)]]); p,v=K[0,10].compute_and_differentiate(t); r=R@(x[:3]-p/AU); w=R@(x[3:]-v/AU); mu=GM[10]; n=np.linalg.norm(r); a=1/(2/n-w@w/mu); h=np.cross(r,w); E=np.cross(w,h)/mu-r/n; ec=np.linalg.norm(E); N=np.array([-h[1],h[0],0]); Q=np.cross(h,N)
    return dict(a=a,e=ec,i=np.degrees(np.arccos(h[2]/np.linalg.norm(h))),node=np.degrees(np.arctan2(N[1],N[0]))%360,peri=np.degrees(np.arctan2(E@Q/np.linalg.norm(Q),E@N/np.linalg.norm(N)))%360,q=a*(1-ec),r=n)
if __name__=='__main__':
    for k,(x,t) in states().items(): P=Path(x,t); print(k,{a:round(b,4) for a,b in elements(P.x,t).items()},[tuple(round(float(q[0]),4) for q in P.geo(j)) for j in (2457000.5,2460000.5)])
