"""Peak R: main-belt check from the shape of the path; bright bodies and planets on S11 camera 1; known objects near the track."""
import sys,pickle,json,os; sys.path[:0]=['/home/user/tess-moving-objects','/home/user/tess-moving-objects/tools/d']
import numpy as np
from search import followup as f, known, orbit
from scipy.optimize import least_squares
D='/home/user/data/fu/s0011_1_2_fast_224_1538/'
h,S=pickle.load(open(D+'orbit.pkl','rb')); fr=S['frame']; T0=2457000+S['t0']; ob=known.tess(11)
t=np.linspace(-11.5,11.5,24)+S['t0']; M=orbit.Model.__new__(orbit.Model); M.__dict__.update(fr); O=ob(t); s=known.sun_state(t+2457000)[0]
M.dt=t-O@M.n/known.CLIGHT*0-S['t0']; M.R=O-s
def path(p): d=M.sky(np.atleast_2d(p)); z=d@M.n; return np.stack([d@M.e/z,d@M.q/z],-1)*206265/21
ref=path(S['chain'][np.argsort(-S['chain_z'])[:50]]).mean(0)
print('spread of the 50 best orbits, px, largest',np.abs(path(S['chain'][np.argsort(-S['chain_z'])[:50]])-ref).max().round(2))
print('best bound orbit at a forced distance: rms and largest misfit to the TESS path (px), elements')
for dl in (1.,1.5,2.,2.5,3.,3.5,4.,4.5,5.,5.5,6.,7.,9.):
    best=None
    for g0 in np.linspace(-3e-3,3e-3,7):
        def r(x): return (path(np.r_[x[:2]*1e-4,x[2:4]*1e-4,np.log(dl),x[4]*1e-3])[0]-ref).ravel()
        def rb(x):
            p=np.r_[x[:2]*1e-4,x[2:4]*1e-4,np.log(dl),x[4]*1e-3][None]; X,V=M.state(p); e=1-0*1; v2=(V@V.T)[0,0]*np.linalg.norm(X)/2/orbit.GM; return np.r_[r(x),50*max(v2-1,0)]
        c=S['chain'][0]; q=least_squares(rb,np.r_[c[:4]*1e4,g0*1e3],x_scale=[1,1,1,1,1])
        if best is None or q.cost<best.cost: best=q
    x=best.x; p=np.r_[x[:2]*1e-4,x[2:4]*1e-4,np.log(dl),x[4]*1e-3][None]; X,V=M.state(p); el=orbit.elements(X,V); R=r(x)
    print('  delta',dl,'rms',np.sqrt((R**2).mean()*2).round(3),'max',np.abs(R).max().round(2),{k:round(float(v[0]),2) for k,v in el.items() if k in 'a e i q r'.split()})
fd=known.field(11,1,2); print('field',type(fd), [k for k in fd][:10] if isinstance(fd,dict) else '')
sx,sy=[np.array(v,float) for v in known.sky2pix(known.wcs_of(fd),217.8432,-37.3674)] if True else (0,0); print('peak pixel by wcs',sx,sy)
from jplephem.spk import SPK; k=known.eph()
for name,b in (('Venus',2),('Mars',4),('Jupiter',5),('Saturn',6),('Uranus',7),('Neptune',8),('Moon',301)):
    q=[]
    for dt in (-11,0,11):
        jd=T0+dt; x=(k[0,b].compute(jd) if b<300 else k[0,3].compute(jd)+k[3,301].compute(jd))/known.AU-ob(S['t0']+dt); q.append(known.unit2sky(x/np.linalg.norm(x)))
    u=known.sky2unit(*q[1]); sep=np.degrees(np.arccos(np.clip(u@known.sky2unit(217.8432,-37.3674),-1,1))); print(name,[tuple(np.round(v,2)) for v in q],'distance from the peak',round(float(sep),1),'deg')
