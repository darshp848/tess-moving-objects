import sys,pickle,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S=sys.path[1] if 0 else '/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
F=Field('/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/s0019_1_1','fast'); h,P=pickle.load(open(S+'peak.pkl','rb')); M=orbit.Model(F,h['x'],h['y']); nm=orbit.tile_norm(F,h); Q=M.path(P['best']['p'])[0]; r=np.random.default_rng(0)
sc=np.array([3e-5,3e-5,1.5e-6,1.5e-6,0,3e-5])
for d in (1.5,2,2.5,3,3.5,4,4.5,5,5.5,6,7,8,10,15):
    ve=np.sqrt(2*orbit.GM/(d+.98)); g=np.linspace(-.8,.8,17)*ve/d; p,_=M.match(Q,np.full(17,np.log(d)),g); z=orbit.zscore(F,M.path(p),nm); k=np.argsort(-z)[:4]; p,z=p[k],z[k]
    def bound(p): X,V=M.state(p); return (V*V).sum(1)<2*orbit.GM/np.linalg.norm(X,axis=1)
    z=np.where(bound(p),z,-9); s=1.
    for it in range(120):
        N=np.repeat(p,16,0)+r.normal(size=(64,6))*sc*s; q=np.where(bound(N),orbit.zscore(F,M.path(N),nm),-9).reshape(4,16); j=q.argmax(1); b=q[np.arange(4),j]; u=b>z; p[u]=N.reshape(4,16,6)[np.arange(4),j][u]; z[u]=b[u]; s=max(.1,s*(1.1 if u.any() else .9))
    b=z.argmax(); X,V=M.state(p[b:b+1]); e=orbit.elements(X,V); print(d,'best z',z[b].round(2),{k:float(v[0].round(2)) for k,v in e.items()},flush=True)
