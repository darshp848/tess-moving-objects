from s30_zfit import *; import pickle
R=[r for r in json.load(open(W+'zl60.json')) if abs(r['day'])<=32 and r['info']<33554432 and r['maglim']>=19.0]; P=np.load(W+'cloud.npy')[:4000]
S=Set(R,P); print(S.n,'images',S.dropped,'dropped')
rng=np.random.default_rng(0); P0=np.concatenate([orb.cloud(6000,seed=21),P]); p,z,ch,_=sample(S,P0,300,96,wide=1.); print('best S/N %.2f'%z,'elements',show(ch),'TESS chi2 %.2f'%tess_chi2(p[None])[0]); g,c=shifts(S,p); print('same orbit moved: S/N here %.2f, 300 shifts max %.2f'%(g,c.max())); print(season(S,p,[-33,-16,-8,0,8,16,33]))
np.save(W+'ch1.npy',ch); np.save(W+'best1.npy',p)
s=orb.sky(ch[::6],[orb.obs(m,'decam') for m in (56600,57000,57650,58050,58380,58750,58800,58850,59040,59080,59160,59180,59200,59220,59257.2,59480,59850)])
for m,q in zip((56600,57000,57650,58050,58380,58750,58800,58850,59040,59080,59160,59180,59200,59220,59257.2,59480,59850),s): print(orb.Time(m,format='mjd').iso[:10],'%.0f'%(m-MJ0),'%.4f %.4f'%tuple(np.median(q,1)),'sd %.1f %.1f arcsec'%tuple(q.std(1)*3600))
