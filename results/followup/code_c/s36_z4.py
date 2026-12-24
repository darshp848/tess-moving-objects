"""Rule 4: the orbit from days -72 to 62 predicts ZTF images never used."""
from s36_zfit import *; import pickle
M=pickle.load(open(W+'modes.pkl','rb')); P0=M[0][3]; print('walkers',len(P0),show(P0))
o=[r for r in json.load(open(W+'zl_season.json')) if r['info']<33554432 and r['maglim']>=19.0 and (r['day']<-72 or r['day']>62)]
rng=np.random.default_rng(5); C=np.cov(P0.T); Q=np.r_[P0,P0[rng.integers(len(P0),size=1400)]+.6*(P0[rng.integers(len(P0),size=1400)]-P0[rng.integers(len(P0),size=1400)])]
E=zs.offs(Q,o); h=int(np.ceil(np.abs(E).max()))+100; print(len(o),'images, spread arcsec (sd, max) by image',np.round(E.std(2).max(1),1).min(),np.round(E.std(2).max(1),1).max(),'half size',h); S=Set(o,Q,half=h); print('used',S.n,'dropped',S.dropped,'depth %.2f'%(25-2.5*np.log10(5/np.sqrt(S.phi.sum()))),'days',S.day.min(),S.day.max())
EN=S.en(Q); g=lambda q:S.sn(None,q,EN)[0]; z=g((0,0)); sh=[(r*np.cos(t),r*np.sin(t)) for t,r in zip(rng.uniform(0,6.283,240),rng.uniform(30,90,240))]; c=np.array([g(s).max() for s in sh[:200]]); i=z.argmax()
print('RULE 4: S/N %.2f; 200 shifts median %.2f max %.2f p %.4f'%(z.max(),np.median(c),c.max(),(1+(c>=z.max()).sum())/201),season(S,Q[i],[-117,-92,-72,62,80,95])); lim=max(4,np.sort(c)[-1])
for mag in (22.0,22.3,22.6):
    v=[]
    for s in sh[200:]:
        j=rng.integers(len(Q)); a,b=S.ab(*EN,s); a=a+10**(.4*(25-mag))*b*np.exp(-((EN[0]-EN[0][j])**2+(EN[1]-EN[1][j])**2)/2/1.6**2); v.append((a.sum(1)/np.sqrt(b.sum(1))).max())
    print('artificial r',mag,'median S/N %.1f, above all controls %.2f'%(np.median(v),(np.array(v)>lim).mean()))
np.save(W+'best4.npy',Q[i])
