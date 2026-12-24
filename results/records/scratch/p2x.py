import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known,clean,vet; from search.stack import Field; from search.clib import L,direct
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
F=Field(S+'n12','fast'); h,P=pickle.load(open(S+'p2.pkl','rb')); M=orbit.Model(F,h['x'],h['y']); Q=M.path(P['best']['p'])[0]; nm=orbit.tile_norm(F,h); z=lambda q:orbit.zscore(F,q,nm)
for n in ('fwd','rev'):
    J=json.load(open(f'/home/user/tess-moving-objects/data/s0019_1_2/peaks_fast_{n}.json')); H=[(round(q['z'],1),round(q['x'],1),round(q['y'],1),round(q['vx'],2),round(q['vy'],2),round(q['delta'],1)) for t in J.values() for q in t['hits']]; H.sort(reverse=True); print(n,'top',H[:8]); print('   near:',[q for q in H if abs(q[1]-848)<8 and abs(q[2]-803)<8][:3])
print('path',Q[[0,len(Q)//2,-1]].round(1).tolist(),'z',z(Q[None]))
g=np.minimum((np.arange(len(F.t))*13//len(F.t)),12).astype('i4'); a,c=direct(F.N,F.D,Q[None,:,0],Q[None,:,1],g,13,clean.UN,clean.UD); print('13 slices',(a[0]/np.sqrt(np.maximum(c[0],.5))/.8).round(1))
r=np.random.default_rng(1); o=np.c_[r.uniform(-700,1000,4000),r.uniform(-20,65,4000)]; o=o[np.hypot(*o.T)>10]; zc=z(Q+o[:,None]); print('control',len(o),'sd',zc.std().round(2),'max',zc.max().round(2)); print('reversed',z((2*Q[len(Q)//2]-Q)[None]))
G=np.stack([a.ravel() for a in np.meshgrid(np.arange(-6,6.1,.5),np.arange(-6,6.1,.5))],1)
for lab,f in (('col+512',lambda x:x+512),('col+1024',lambda x:x+1024),('col-512',lambda x:x-512),('2047-x',lambda x:2047-x),('1023-x',lambda x:1023-x),('3071-x-1024... =2*1024+1023-x',lambda x:3071-x)):
    q=Q.copy(); q[:,0]=f(q[:,0]); print('  ghost',lab,z(q+G[:,None]).max().round(2))
A=(a.sum())/(c.sum()); gn=np.load(F.d/'norm_fast.npy')[int(803//128),int(848//128)]; fl=A/np.sqrt(gn); print('flux',fl.round(3),'V',(21.09-2.5*np.log10(fl)).round(2))
