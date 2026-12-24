import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,geom,known; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
nm={'peak':('s0019_1_1','peak.pkl'),'peaknew':('n11','peak.pkl'),'p2':('n12','p2.pkl'),'p3':('s0023_1_2','p3.pkl'),'rg':('s0019_1_1','rg.pkl')}[sys.argv[1]]
F=Field(S+nm[0],'slow' if sys.argv[1]=='p3' else 'fast'); h,P=pickle.load(open(S+nm[1],'rb')); M=orbit.Model(F,h['x'],h['y']); no=orbit.tile_norm(F,h); r=np.random.default_rng(0)
ts=M.t0+M.dt; E=np.array([known.eph()[0,3].compute(t+2457000)+known.eph()[3,399].compute(t+2457000) for t in ts])/known.AU-known.sun_state(ts+2457000)[0]
T0=M.R.copy(); W=T0-E; print('TESS from Earth, largest au',np.linalg.norm(W,axis=1).max().round(5),'px at median distance',(np.linalg.norm(W-W.mean(0),axis=1).max()/np.median(P['delta'])*206265/21).round(2),'z',orbit.zscore(F,M.path(P['best']['p']),no))
O=known.tess(F.meta["sector"]); s=known.sun_state; k=r.choice(len(P['chain']),6,replace=False); base=np.r_[P['best']['p'],P['chain'][k]]; cov=np.cov(P['chain'][::50].T); C=np.linalg.cholesky(cov+1e-18*np.eye(6))
def ok(p): X,V=M.state(p); return ((V*V).sum(1)<2*orbit.GM/np.linalg.norm(X,axis=1))&(p[:,4]>np.log(.8))&(p[:,4]<np.log(100))
def fit(R,n=90,p=None):
    M.R=R; p=base.copy() if p is None else p; z=orbit.zscore(F,M.path(p),no); st=np.full(len(p),1.)
    for it in range(n):
        N=(p[:,None]+st[:,None,None]*(r.normal(size=(len(p),14,6))@C.T)).reshape(-1,6); q=np.where(ok(N),orbit.zscore(F,M.path(N),no),-9).reshape(len(p),14); j=q.argmax(1); b=q[np.arange(len(p)),j]; u=b>z; p[u]=N.reshape(len(p),14,6)[u,j[u]]; z[u]=b[u]; st=np.where(u,st*1.2,np.maximum(st*.85,.05))
    return z.max(),float(np.exp(p[z.argmax(),4]))
print('amplitude of the TESS-Earth parallax (1 = real), best z with all six orbit parameters free, distance')
A=np.arange(-1,3.01,.25); Z=[]
for a in A: v,d=fit(E+a*W); Z.append(v); print('  %.2f  %.2f  %.2f'%(a,v,d),flush=True)
Z=np.array(Z); q=np.argsort(-Z)[:1][0]; j=slice(max(0,q-2),q+3); c=np.polyfit(A[j],Z[j]**2/2,2); print('peak at',(-c[1]/2/c[0]).round(2),'+-',(1/np.sqrt(-2*c[0])).round(2),'S/N^2/2 gain over amplitude 0:',(Z.max()**2/2-Z[A==0][0]**2/2).round(1))
print('phase: TESS offset taken dt days later'); 
for dt in (-6,-4,-3,-2,-1,0,1,2,3,4,6):
    t2=ts+dt; W2=O(t2)-(np.array([known.eph()[0,3].compute(t+2457000)+known.eph()[3,399].compute(t+2457000) for t in t2])/known.AU); v,d=fit(E+W2); print('  %+d  %.2f  %.2f'%(dt,v,d),flush=True)
