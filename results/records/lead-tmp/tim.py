import sys,time; sys.path.insert(0,'.')
from search import stack,geom
import numpy as np
F=stack.Field('data/s0019_1_2','fast'); T=F.tile(1024,1024)
for tol,dv,ns,sdv in ((.7,.13,16,.6),(1.,.16,16,.6),(1.,.16,12,.6),(1.,.16,20,.7),(1.,.16,16,.8)):
  c={**F.cfg,'dv':dv,'nseg':ns,'seg_dv':sdv}; F.cfg=c
  e=np.linspace(F.t[0],F.t[-1]+1e-6,ns+1); tb=np.searchsorted(F.t,e); F.tb=np.unique(tb).astype('i4')
  par,ng=geom.tracks(T,c,tol); p=stack.plan(F,T,par,1); a=time.time(); 
  o=stack.stack(F,1024,1024,par[:1],T,1,100.); b=time.time(); o=stack.stack(F,1024,1024,par,T,1,100.)
  l1=sum(int(p['rw'][s])*int(p['rh'][s]) for s in p['l1seg'])
  print(tol,dv,ns,sdv,len(par),ng,'l1 cells',len(p['l1seg']),l1*4/1e9,'GB',round(time.time()-b,1),'s; setup only',round(b-a,2),flush=True)
