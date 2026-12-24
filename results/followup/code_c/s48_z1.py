"""One free orbit through the +-32 d images; its spread at later dates."""
from s48_zfit import *
R=[r for r in json.load(open(W+'zl60.json')) if abs(r['day'])<=32 and r['info']<33554432 and r['maglim']>=19.0]; P=np.load(W+'cloud.npy'); S=Set(R,P,nw=7); print(S.n,'images',S.dropped,'dropped')
P0=np.concatenate([orb.cloud(12000,seed=21),P]); c=[]
for sd in (1,2):
    p,z,ch,_=sample(S,P0,400,96,seed=sd); c.append(ch); print('best S/N %.2f'%z,show(ch),'TESS chi2 %.2f'%tess_chi2(p[None])[0],flush=True)
g,s_=shifts(S,p); print('same orbit at 300 shifts: max %.2f'%s_.max(),season(S,p,[-33,-16,0,16,33])); ch=np.concatenate(c); np.save(W+'ch1.npy',ch); np.save(W+'best1.npy',p)
D_=(-60,-45,45,80,-120,280,-280,420,-460,730,-1000,-1400); q=orb.sky(ch[::max(1,len(ch)//400)],[orb.obs(MJ0+d,'geo') for d in D_])
for d,s in zip(D_,q): print(d,orb.Time(MJ0+d,format='mjd').iso[:10],np.median(s,1).round(3),'sd arcsec',(s.std(1)*3600).round(1))
