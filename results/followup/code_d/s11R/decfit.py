"""Orbit from TESS and the DECam places so far (ground.json); regions and motion at later exposures."""
from joint import *
import sys
G=json.load(open('ground.json')); obs=[tuple(o) for o in G]; b=fitbest(obs,n=6); print('chi2',round(b['chi2'],2),'dof',b['dof'],'residuals "',(b['res'].reshape(-1,2)*np.array([[o[4]] for o in obs])).round(3).tolist(),{a:round(v,4) for a,v in b['el'].items()},'delta',round(b['delta'],3))
rng=np.random.default_rng(0)
if '--mc' in sys.argv or len(obs)<=2:      # one night: weight the TESS chain by the ground places after moving each member onto them
    s=ch[rng.choice(len(ch),3000,replace=False)]; OB=[observer(o[0],o[1]) for o in obs]
    for _ in range(3):
        r,_q=resid(s,obs,OB); R=np.vstack([r,TW(s)]); J=np.empty((len(R),4,len(s))); st=ch[:,:4].std(0)*.05
        for j in range(4): B=s.copy(); B[:,j]+=st[j]; J[:,j]=(np.vstack([resid(B,obs,OB)[0],TW(B)])-R)/st[j]
        for i in range(len(s)): s[i,:4]-=np.linalg.lstsq(J[:,:,i]*st,R[:,i],rcond=None)[0]*st
    r,_q=resid(s,obs,OB); c=(r**2).sum(0)+(TW(s)**2).sum(0); w=np.exp(-.5*(c-c.min())); P=s[rng.choice(len(s),4000,p=w/w.sum())]; P[:,:4]+=rng.normal(size=(len(P),4))@np.linalg.cholesky(np.cov((ch[:,:4]-B_(ch)@K).T)).T*.3; print('chi2 of the members',np.percentile(c,[1,16,50,84]).round(2),'effective',round(float(w.sum()**2/(w**2).sum())))
    r,_q=resid(P,obs,OB); c=(r**2).sum(0); w=np.exp(-.5*c); P=P[rng.choice(len(P),2000,p=w/w.sum())]
else: P=rng.multivariate_normal(b['p'],b['cov'],2000)
_,q=orbits(P,[o[0] for o in obs]); print({a:np.percentile(v,[2.5,50,97.5]).round(4).tolist() for a,v in q['el'].items()}); np.save(D+'post.npy',P); pickle.dump(b,open(D+'decfit.pkl','wb'))
TT=json.load(open('targets.json')); O,_=orbits(P,[t for _,t,_ in TT])
for nme,t,code in TT:
    U=O.seen(*observer(t,code))[0]; m=np.median(U,1); ra,de=[float(v) for v in known.unit2sky(m/np.linalg.norm(m))]; e,n=f.offsets(U,ra,de); C_=np.cov(e,n); ev,ec=np.linalg.eigh(C_); V=O.seen(*observer(t+1/24,code))[0]; a,c=f.offsets(V,ra,de)
    print(nme,round(t-m0,2),'RA %.6f Dec %.6f'%(ra,de),'sigma "',np.sqrt(ev[::-1]).round(2).tolist(),'95% E',np.percentile(e,[2.5,97.5]).round(1).tolist(),'N',np.percentile(n,[2.5,97.5]).round(1).tolist(),'motion "/h',round(float(np.median(a-e)),2),round(float(np.median(c-n)),2))
