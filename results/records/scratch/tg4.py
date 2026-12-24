import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
s,c,k=map(int,sys.argv[1:4]); F=Field(f'/home/user/tess-moving-objects/data/s{s:04}_{c}_{k}','slow'); h,P=pickle.load(open(S+'p4.pkl','rb')); el=orbit.pack(P['frame'],P['chain'],P['chain_z'])['el']; av=[]
for o in known.load_known(s,c,k,log=lambda *a,**q:0):
    if o['rate_px_day']<8 and o['V']<21.5: print('known slow',o['name'],o['V'],o['x'],o['y'],o['vx'],o['vy']); av.append((o['x'],o['y'],30))
W=dict(lo=('e<0.6',el['e']<.6),all=('all',el['e']<2))
for lab,m in [W[sys.argv[4]]]:
    S2=dict(P); S2['chain']=P['chain'][m]; S2['chain_z']=P['chain_z'][m]; T=orbit.targeted(s,c,k,S2,mode='slow',F=F,nmax=int(sys.argv[5]),ncontrol=int(sys.argv[6]),reach=450,avoid=av); tr=T.pop('track'); print(lab,json.dumps(T)); print(tr[0],tr[7],tr[-1],flush=True)
