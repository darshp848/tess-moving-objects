from env import *
import inspect
from search import joint
src=inspect.getsource(joint.posterior).replace("(V * V).sum(1) < ve**2","(V * V).sum(1) < 1.6*ve**2").replace("def posterior","def post2"); exec(src,joint.__dict__)
D7=SC/'s0037_1_2'; F1,F2=stack.Field(D,'fast'),stack.Field(D7,'fast'); h1,Sj=pickle.load(open(SC/'orbit_j.pkl','rb')); h2=json.load(open(SC/'hit37.json'))
S=joint.post2([F1,F2],[h1,h2],Sj,walkers=64,steps=1300,n=2000); S['sector']=11;S['cam']=1;S['ccd']=4; pickle.dump((h1,S),open(SC/'orbit_h.pkl','wb')); print(json.dumps(S['summary'])); q=S['el']; 
E=q['e']; X=S['helio']; en=(X[:,3:]**2).sum(1)/2-orbit.GM/np.linalg.norm(X[:,:3],axis=1); print('1/a',np.percentile(-2*en/orbit.GM,[2.5,50,97.5])); vr=(X[:,:3]*X[:,3:]).sum(1)/np.linalg.norm(X[:,:3],axis=1); print('radial speed km/s',np.percentile(vr*1731.46,[2.5,50,97.5]))
Z=S['sector_z']; tot=(Z**2).sum(1)/2; bound=None
C_=S['chain']; P=orbit.pack(S['frame'],C_[::5],np.zeros(len(C_[::5]))); b=P['el']['e']<1; t=tot[::5]; print('share bound',b.mean(),'best lnL bound',t[b].max() if b.any() else None,'unbound',t[~b].max())
