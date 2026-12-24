import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,geom,known; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
F=Field(S+'n12','fast'); x,y,v,d=848.31,803.18,np.array([6.888,.798]),17.5
T=F.tile(768,768); c=np.zeros(2); g=lambda c: geom.linear(F.t,T.path(d,c[0],c[1]),F.tref); s=1e-4
for _ in range(4): J=np.array([(g(c+s*e)-g(c))/s for e in np.eye(2)]).T; c=c+np.linalg.solve(J,v-g(c))
h=dict(x=x,y=y,tx=768,ty=768,delta=d,va=float(c[0]),vb=float(c[1]),vx=6.888,vy=.798); print(h)
print('hit path z (unit sd .8)',orbit.zscore(F,orbit.hit_path(F,h)[None],orbit.tile_norm(F,h)))
P=orbit.posterior(F,h,steps=1500); print(json.dumps(P['summary'])); pickle.dump((h,P),open(S+'p2.pkl','wb'))
