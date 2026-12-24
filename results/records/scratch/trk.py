import sys,pickle,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known,load
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
w_,s_,c_,k_=sys.argv[1],*map(int,sys.argv[2:5]); h,P=pickle.load(open(S+w_+'.pkl','rb')); r=np.random.default_rng(0); k=r.choice(len(P['chain']),40000,replace=False); q=orbit.pack(P['frame'],P['chain'][k],P['chain_z'][k])
fd=known.field(s_,c_,k_); w=known.wcs_of(fd); ob=known.tess(s_); t=np.linspace(fd['t0'],fd['t1'],3); O=orbit.Orbits(q['bary'],q['jd'],q['jd'].min()-3,t[-1]+2457003,h=4.)
X=np.stack([np.stack(known.sky2pix(w,*known.unit2sky(O.seen(a+2457000,ob(a))[0])),1) for a in t],1); on=np.isfinite(X).all((1,2)); on&=((X>0)&(X<2047)).all(2).any(1)
n=lambda Y:len(np.unique(np.rint(Y.reshape(len(Y),-1)/.7).astype(int),axis=0))
for lab,m in (('all',on),('e<0.6',on&(q['el']['e']<.6)),('e<0.6 prograde',on&(q['el']['e']<.6)&(q['el']['i']<90)),('e<0.6 retrograde',on&(q['el']['e']<.6)&(q['el']['i']>90))):
    Y=X[m]; print(lab,'orbits',m.sum(),'tracks 0.7px',n(Y),'from half',n(Y[::2]),'x 2.5/50/97.5',np.percentile(Y[:,1,0],[2.5,50,97.5]).round(),'y',np.percentile(Y[:,1,1],[2.5,50,97.5]).round())
m=q['el']['e']<.6; print('share on chip e<0.6',(on&m).sum()/m.sum()); K=load.frames(s_,c_,k_); print('frames',len(K),'span',t[0],t[-1])
