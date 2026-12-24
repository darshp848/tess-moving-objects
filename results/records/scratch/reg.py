import sys,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known; from search.stack import Field; from search.test_orbit import start; from search.clib import L,direct; from search import clean
from scipy.interpolate import CubicSpline
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
F=Field(S+'s0019_1_2','fast'); z=next(o for o in known.load_known(19,1,2) if o['desig']=='54598'); d=orbit.drift(F.meta,1724,1309); print('drift first,last',d[0].round(3),d[-1].round(3))
A=np.array(z['track']); Q=np.c_[CubicSpline(A[:,0],A[:,1])(F.t),CubicSpline(A[:,0],A[:,2])(F.t)]
for lab,add in (('no drift',0),('with drift',np.c_[np.interp(F.t,d[:,0],d[:,1]),np.interp(F.t,d[:,0],d[:,2])])):
    o=[]
    for k in range(6):
        m=(np.arange(len(F.t))*6//len(F.t)==k).astype('i4'); g=np.arange(-1,1.01,.1); X,Y=np.meshgrid(g,g); P=Q+add+np.c_[X.ravel(),Y.ravel()][:,None]; a,b=direct(F.N,F.D,P[...,0],P[...,1],m,2,clean.UN,clean.UD); s=a[:,1]/np.sqrt(np.maximum(b[:,1],.1)); w=np.clip(s-.8*s.max(),0,None); o.append((round((w*X.ravel()).sum()/w.sum(),3),round((w*Y.ravel()).sum()/w.sum(),3)))
    print(lab,'measured minus JPL px by sixth of the sector',[tuple(map(float,q)) for q in o])
h=start(F,z); init=orbit.Model.__init__
for reg,cap in ((True,1e9),(False,1e9),(False,30.)):
    orbit.Model.__init__=lambda s,F,x,y,register=True,reg=reg: init(s,F,x,y,reg); orbit.ZCAP=cap
    T=orbit.posterior(F,h,steps=900,log=lambda *a,**k:0); print('drift correction',reg,'S/N cap',cap,'r',T['summary']['r'],'delta',T['summary']['delta'],flush=True); orbit.horizons_check(T,'54598',[20,32,60])
