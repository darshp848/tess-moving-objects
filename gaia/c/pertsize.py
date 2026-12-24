import sys;sys.path.insert(0,'/home/user/w/ga/gaia');sys.path.insert(0,'code')
import geom as M,numpy as np,pandas as pd,requests
from scipy.interpolate import CubicSpline
pl=np.load('ga/work/planets.npy');PM=2.959122082855911e-4*np.array([1.0,1/1047.348644,1/3497.9018,1/22902.98,1/19412.26]);S=[CubicSpline(pl[b,:,0]-M.T0,pl[b,:,1:4]) for b in range(5)]
def full(x,v,t0,T,h=2.):
    f=lambda t,x:sum(PM[b]*(S[b](t)-x)/np.linalg.norm(S[b](t)-x)**3 for b in range(5))
    x=x.copy();v=v.copy();t=t0;out={0:np.zeros(3)};x0,v0=x.copy(),v.copy()
    for k in range(int(T/h)):
        a=f(t,x);xm=x+.5*h*v+.125*h*h*a;b=f(t+h/2,xm);y=x+h*v+.5*h*h*b;c=f(t+h,y);x=x+h*v+h*h/6*(a+2*b);v=v+h/6*(a+4*b+c);t+=h
        if (k+1)%15==0:out[t-t0]=x-(x0+v0*(t-t0)+np.array(M.grav(x0,v0,t-t0)))
    return out
for nm,sp in(('4489 Dracius',20004489),('11552 Boucolion',20011552),('Chiron',20002060),('Chariklo',20010199)):
    r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND=f"'DES={sp};'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'VECTORS'",CENTER="'@0'",TLIST="'2458250.5'",VEC_TABLE="'2'",REF_PLANE="'FRAME'",OUT_UNITS="'AU-D'",CSV_FORMAT="'YES'"),timeout=60).text
    c=r.split('$$SOE')[1].split('$$EOE')[0].strip().split(',');s=np.array([float(q) for q in c[2:8]]);o=full(s[:3],s[3:],350.5,390.)
    R=np.linalg.norm(s[:3]);print(nm,'r %.2f'%R,{int(t):round(np.linalg.norm(d)/R*206265,1) for t,d in o.items() if t in(30,60,120,180,270,390)})
