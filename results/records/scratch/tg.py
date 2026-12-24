import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
F=Field('/home/user/tess-moving-objects/data/s0050_1_2','slow'); h,P=pickle.load(open(S+'p3.pkl','rb')); el=orbit.pack(P['frame'],P['chain'],P['chain_z'])['el']; m=(el['e']<.6); print('chain e<.6',m.mean())
for o in known.load_known(50,1,2): 
    if o['rate_px_day']<8 and o['V']<21.5: print('known slow',o['name'],o['V'],o['x'],o['y'],o['vx'],o['vy'])
print('known near the peak',known.match(50,1,2,F.tref,1306.5,211.9,3.59,-.02,tol_px=60,tol_v=3))
for lab,q in (('e<0.6',m),):
    S2=dict(P); S2['chain']=P['chain'][q]; S2['chain_z']=P['chain_z'][q]; T=orbit.targeted(50,1,2,S2,mode='slow',F=F,nmax=60000,ncontrol=300,reach=500,avoid=[(1782,201,60)]); tr=T.pop('track'); print(lab,json.dumps(T)); print(tr[0],tr[7],tr[-1],flush=True)
