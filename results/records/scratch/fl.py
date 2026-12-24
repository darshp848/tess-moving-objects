import sys,pickle,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,clean
from search.stack import Field
from search.clib import L,direct
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
F=Field('/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/s0019_1_1','fast'); G=np.load(F.d/'norm_fast.npy')
z=np.zeros(len(F.t),'i4')
for w,V in (('rg',20.48),('peak',None)):
    h,P=pickle.load(open(S+w+'.pkl','rb')); M=orbit.Model(F,h['x'],h['y']); Q=M.path(P['best']['p']); nm=np.array([G[int(np.clip(y,0,2047))//128,int(np.clip(x,0,2047))//128] for x,y in Q[0]])
    # flux with the local weight scale of each bin
    ix=np.clip(np.floor(Q[0]).astype(int),0,2046); fr=Q[0]-ix; k=np.arange(len(F.t))
    def bl(A): return sum(A[k,ix[:,1]+j,ix[:,0]+i]*(fr[:,0] if i else 1-fr[:,0])*(fr[:,1] if j else 1-fr[:,1]) for i in (0,1) for j in (0,1))
    on=(Q[0]>0).all(1)&(Q[0]<2047).all(1); n=bl(F.N)/clean.UN*on; d=bl(F.D)/clean.UD*on; A=(n*np.sqrt(nm)).sum()/(d*nm).sum(); s=n.sum()/np.sqrt(d.sum()); print(w,'flux e/s',A.round(3),'mag V (T+.65)',(20.44+.65-2.5*np.log10(A)).round(2),'known V',V,'S/N',s/.8,'bins',on.sum())
    # control: same path moved
    r=np.random.default_rng(1); o=r.uniform(-60,60,(4000,2)); o=o[np.hypot(*o.T)>8]; zc=orbit.zscore(F,Q+o[:,None],orbit.tile_norm(F,h)); print('  control',len(o),'median',np.median(zc).round(2),'sd',zc.std().round(2),'max',zc.max().round(2)); zr=orbit.zscore(F,2*np.array([h['x'],h['y']])-Q,orbit.tile_norm(F,h)); print('  reversed path',zr)
    for a in (0,1): 
        for s_ in (-1.,-.5,.5,1.): 
            o=np.zeros(2); o[a]=s_; print('  shift',o,orbit.zscore(F,Q+o,orbit.tile_norm(F,h)).round(1),end='')
    print()
