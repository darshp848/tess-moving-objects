"""Separate orbits that the ZTF images of days -72 to 62 and TESS allow nearly as well as the best one (many sampler starts)."""
from s36_z2 import *
W2=[]
for sd in range(10,34):
    v,z,p,X=stat((0,0,0,0),sd,steps=200); W2.append((v,z,p,X))
W2.sort(key=lambda q:-q[0]); M=[]
ep=[orb.obs(MJ0+d,'geo') for d in (-72,-30,0,30,62)]; pl_=lambda p:orb.sky(np.atleast_2d(p),ep)
for v,z,p,X in W2:
    s=pl_(p)[:,:,0]
    if all(np.abs(s-m[4]).max()*3600>4 for m in M): M.append((v,z,p,X,s))
print('starts',len(W2),'separate orbits',len(M))
for v,z,p,X,s in M: print('value %.2f outside S/N %.2f'%(v,z),{a:round(float(b[0]),3) for a,b in orb.els(p[None]).items()},season(O,p,[-72,-32,32,62]),'spread at -72,-30,0,30,62 (arcsec)',(pl_(X[::4]).std(2).max(1)*3600).round(1))
import pickle; pickle.dump([(v,z,p,X) for v,z,p,X,s in M],open(W+'modes.pkl','wb'))
