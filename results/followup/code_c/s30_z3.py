"""Fit one orbit to all ZTF images of the 2020-21 season; predict CFHT February 2021 and other dates."""
from s30_zfit import *
R=[r for r in json.load(open(W+'zl_season.json')) if r['info']<33554432 and r['maglim']>=19.0]; P=np.load(W+'ch1.npy'); b=np.load(W+'best2a.npy'); S=Set(R,P); print(S.n,'images',S.dropped,'dropped')
rng=np.random.default_rng(6); C=np.cov(P.T); P0=np.r_[P[rng.choice(len(P),4000)],b+rng.multivariate_normal(np.zeros(6),C*.1,3000)]
p,z,ch,_=sample(S,P0,400,96,wide=1.); print('best S/N %.2f'%z,show(ch),'TESS chi2 %.2f'%tess_chi2(p[None])[0]); g,c=shifts(S,p); print('300 rigid shifts max %.2f'%c.max()); print(season(S,p,[-90,-60,-32,-16,0,16,32,60,90,137]))
np.save(W+'ch3.npy',ch); np.save(W+'best3.npy',p)
Q=ch[::max(1,len(ch)//1500)]
for n,m,s in (('CFHT 2583273',59257.2,'cfht'),)+tuple((orb.Time(m,format='mjd').iso[:10],m,'geo') for m in (56600,57000,57650,58050,58380,58700,58750,58800,58850,59040,59460,59500,59550,59850,60250,60600,61400)):
    q=orb.sky(Q,[orb.obs(m,s)])[0]; print(n,'day %.0f'%(m-MJ0),'%.5f %.5f'%tuple(np.median(q,1)),'sd %.1f %.1f arcsec'%(q[0].std()*3600*np.cos(np.radians(q[1].mean())),q[1].std()*3600),flush=True)
