import sys,json,numpy as np;sys.path.insert(0,'.')
from search import stack,geom,clean
F=stack.Field('data/s0059_1_4','slow');x0,y0=1024,1536;T=F.tile(x0,y0);par,_=geom.tracks(T,F.cfg);m,sd,n,_=stack.noise(F,T,par,1,x0,y0,50.)
# tracks with the predicted mean velocity -4.13, ~0 at distances 33-37 au
def best(cx,cy,wx=9,wy=2.5):
  o=(-9,)
  for d in(32.,34.,36.):
    a,b=T.grid(d,.04);X,Y=T.paths(np.full(len(a),d),a,b);v=np.stack([np.polyfit(F.t-F.t.mean(),X[k],1)[0] if 0 else 0 for k in range(0)]) if 0 else None
    t=F.t-F.t.mean();vx=(X-X.mean(1,keepdims=True))@t/(t@t);vy=(Y-Y.mean(1,keepdims=True))@t/(t@t);k=np.where((abs(vx+4.13)<.06)&(abs(vy)<.12))[0]
    if cx==1203 and not len(k): print(d,len(a),vx.min(),vx.max(),vy.min(),vy.max())
    if not len(k): continue
    for dx in np.arange(-wx,wx+.1,.5):
      for dy in np.arange(-wy,wy+.1,.5):
        A,B,z=stack.score(F,X[k]+cx+dx,Y[k]+cy+dy);j=z.argmax()
        if (z[j]-m)/float(sd(4.13))>o[0]: o=((z[j]-m)/float(sd(4.13)),cx+dx,cy+dy,d,vx[k][j],vy[k][j],B[j].sum(),(A[j]/np.sqrt(np.maximum(B[j],.1))).round(1).tolist())
  return o
b=best(1203,1565,4,1);print('box 8x2 at prediction',b)
r=np.random.default_rng(3);P=np.c_[r.uniform(1034,1270,700),r.uniform(1540,1788,700)];P=P[np.hypot(P[:,0]-1203,P[:,1]-1565)>25][:600]
c=[];
import time;t0=time.time()
for p in P:
  if time.time()-t0>520: break
  o=best(*p,4,1);c.append(o[0]) if o[0]>-9 and o[6]>80 else 0
c=np.array(c);print('controls',len(c),'at or above',(c>=b[0]).sum(),'top',np.sort(c)[-6:].round(2),'median',np.median(c).round(2),'rms',c.std().round(2))
