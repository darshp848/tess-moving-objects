import sys,numpy as np;sys.path.insert(0,'.')
from search import stack,geom
F=stack.Field('data/s0019_1_1','slow');T=F.tile(256,1024);par,ng=geom.tracks(T,F.cfg);print(len(par),ng,np.unique(par[:,0]).round(0),F.tb,len(F.t))
X,Y=T.paths(par[:,0],par[:,1],par[:,2]);k=np.where((abs(par[:,3]-4.66)<.2)&(abs(par[:,4]-.13)<.2))[0];print(len(k),par[k][:,[0,3,4]].round(2)[:12])
for dx,dy in((276.8,1027.),(277.3,1027.5)):
  a,b,z=stack.score(F,X+dx,Y+dy);j=z.argmax();print('best grid track',z[j],par[j],b[j].sum())
m,sd,n,_=stack.noise(F,T,par,1,256,1024,46.);wt=np.ascontiguousarray(1/sd(np.hypot(par[:,3],par[:,4])),'f4')
Z,idx,bd=stack.stack(F,256,1024,par,T,1,46.,wt);print(Z[0:6,17:25].round(1),idx[3,20]); print(np.unravel_index(Z.argmax(),Z.shape),Z.max())
from scipy.ndimage import maximum_filter
