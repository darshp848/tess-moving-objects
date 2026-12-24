"""Test 2a: the chain fitted to days -32..32 predicts the other images of the season. Then one fit to everything."""
from s30_zfit import *
R=[r for r in json.load(open(W+'zl_season.json')) if r['info']<33554432 and r['maglim']>=19.0]; ch=np.load(W+'ch1.npy'); rng=np.random.default_rng(5); Q=ch[rng.choice(len(ch),2000)]
E=zs.offs(Q,R); mg=[int(max(60,np.ceil(np.abs(e).max())+130)) if abs(r['day'])>32 else 0 for e,r in zip(E,R)]
o=[r for r in R if abs(r['day'])>32]; print('margin',max(mg)); S=Set(o,Q,half=max(mg)); print(S.n,'images',S.dropped,'dropped','depth of the stack %.2f'%(25-2.5*np.log10(5/np.sqrt(S.phi.sum()))),'days %.0f to %.0f'%(S.day.min(),S.day.max()))
EN=S.en(Q); g=lambda o:S.sn(None,o,EN)[0]; z=g((0,0)); c=[]
while len(c)<200:
    a=rng.uniform(-120,120,2)
    if 40<np.hypot(*a)<120: c.append(g(a).max())
c=np.array(c); i=z.argmax(); print('TEST 2a: best S/N %.2f; 200 shifted places median %.2f max %.2f; p %.4f'%(z.max(),np.median(c),c.max(),(1+(c>=z.max()).sum())/201)); print('best orbit',season(S,Q[i],[-90,-60,-32,32,60,90,137]),'elements',show(Q[i:i+1]))
np.save(W+'best2a.npy',Q[i])
