import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import joint,orbit,known,clean; from search.stack import Field; from search.clib import L,direct
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; D='/home/user/tess-moving-objects/data/'
F=Field(D+'s0059_1_4','slow'); h,J=pickle.load(open(S+'j4.pkl','rb')); r=np.random.default_rng(0); q=np.r_[J['best']['p'],J['chain'][r.choice(len(J['chain']),3000,replace=False)]]
fd=known.field(59,1,4); 
X=joint.Far(F,dict(x=1100.,y=1577.,tx=1024,ty=1536,delta=35.,va=.0037,vb=0.),J['frame'],register=False).nodes(orbit.pack(J['frame'],q,np.zeros(len(q)))); m=X[:,4]; print('mid-sector pixel best',m[0].round(1),'2.5/50/97.5% x',np.percentile(m[:,0],[2.5,50,97.5]).round(1),'y',np.percentile(m[:,1],[2.5,50,97.5]).round(1),'ends',X[0,[0,-1]].round(1).tolist())
f=joint.Far(F,dict(x=float(m[0,0]),y=float(m[0,1]),tx=int(m[0,0])//256*256,ty=int(m[0,1])//256*256,delta=35.,va=.0037,vb=0.),J['frame']); Q=f.path(q)
def z(Q):
    a,b=direct(F.N,F.D,Q[...,0],Q[...,1],np.zeros(len(F.t),'i4'),1,clean.UN,clean.UD); return a[:,0]/np.sqrt(np.maximum(b[:,0],1e-3)),b[:,0],a[:,0]/np.maximum(b[:,0],1e-3)
key=np.unique(np.rint(Q[:,[0,len(F.t)//2,-1]].reshape(len(Q),-1)/.5),axis=0,return_index=True)[1]; U=Q[key]; print('distinct tracks',len(U)); s,b,_=z(U); ct=[]; al=[]
for i in range(1000):
    o=r.uniform(-250,250,2)
    if np.hypot(*o)<15: continue
    c,_,_=z(U+o); ct.append(c.max()); al.append(c[0])
al=np.array(al); sd=1.48*np.median(abs(al-np.median(al))); ct=np.array(ct)/sd; j=s.argmax(); print('spread of single tracks',sd.round(3)); print('S59 best on the joint orbit S/N %.2f, best-fit orbit %.2f; controls median %.2f 95%% %.2f max %.2f p %.4f'%(s[j]/sd,z(Q[:1])[0][0]/sd,np.median(ct),np.percentile(ct,95),ct.max(),(1+(ct>=s[j]/sd).sum())/(1+len(ct))))
B=U[j:j+1]; g=np.minimum(np.arange(len(F.t))*13//len(F.t),12).astype('i4'); a,c=direct(F.N,F.D,B[...,0],B[...,1],g,13,clean.UN,clean.UD); print('13 slices',(a[0]/np.sqrt(np.maximum(c[0],.3))/sd).round(1),'weights',c[0].round(1),'mid',B[0,len(F.t)//2].round(1))
n=np.load(F.d/'norm_slow.npy')[int(m[0,1])//128,int(m[0,0])//128]; ff=a.sum()/c.sum()/np.sqrt(n); print('flux %.3f +- %.3f (S19 0.337 +- 0.031)'%(ff,sd/np.sqrt(c.sum()*n)))
ref=np.load(F.d/'ref.npy',mmap_mode='r'); x0,y0=B[0,len(F.t)//2]; print('star flux along the path (ref, e/s), max in 5x5 boxes:',[int(ref[int(y)-2:int(y)+3,int(x)-2:int(x)+3].max()) for x,y in B[0][::max(1,len(F.t)//14)]],'chip median',int(np.median(ref[::8,::8])))
K=json.load(open(F.d/'peaks_slow_fwd.json')); print('blind hits within 12 px:',[(round(q['z'],2),round(q['x'],1),round(q['y'],1),round(q['vx'],2),round(q['vy'],2)) for v in K.values() for q in v['hits'] if np.hypot(q['x']-x0,q['y']-y0)<12],'lowest z kept in that tile',min([q['z'] for q in K[f'{int(x0)//256*256}_{int(y0)//256*256}']['hits']],default=None))
b_=z(U)[1]; print('weight on the path',b_.min().round(0),b_.max().round(0),'typical',np.median([z(U[:1]+r.uniform(-200,200,2))[1][0] for _ in range(200)]).round(0))
