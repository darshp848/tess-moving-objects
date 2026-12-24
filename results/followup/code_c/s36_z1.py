from s36_zfit import *
R=[r for r in json.load(open(W+'zl60.json')) if abs(r['day'])<=32 and r['info']<33554432 and r['maglim']>=19.0]; P=np.load(W+'cloud.npy'); S=Set(R,P); print(S.n,'images',S.dropped,'dropped')
P0=np.concatenate([orb.cloud(12000,seed=21),P])
for sd in (1,2):
    p,z,ch,_=sample(S,P0,400,128,seed=sd); print('best S/N %.2f'%z,show(ch),'TESS chi2 %.2f'%tess_chi2(p[None])[0]); g,c=shifts(S,p); print('  same orbit at 300 shifts: max %.2f'%c.max(),season(S,p,[-33,-16,0,16,33]))
    q=orb.sky(ch[::8],[orb.obs(MJ0+d,'geo') for d in (-60,-32,0,32,60,90)]); print('  spread arcsec E N at -60,-32,0,32,60,90:',[tuple((s.std(1)*3600).round(1)) for s in q]); np.save(W+f'ch1_{sd}.npy',ch)
np.save(W+'ch1.npy',np.r_[np.load(W+'ch1_1.npy'),np.load(W+'ch1_2.npy')])
# control for the free fit: the TESS track moved to other places, whole procedure repeated
rng=np.random.default_rng(4); c=[]
b=P0-0
L=orb.trk['line']
import time; t=time.time()
G=Set(R,P,half=int(max(np.percentile(np.hypot(*e),99.5) for e in zs.offs(P,R)))+150); EN=[G.en(P0[i:i+1500]) for i in range(0,len(P0),1500)]
f=lambda o:max(G.sn(None,o,e)[0].max() for e in EN); z0=f((0,0))
while len(c)<200:
    a=rng.uniform(-140,140,2)
    if 35<np.hypot(*a)<140: c.append(f(a))
c=np.array(c); print('cloud of %d orbits, unrounded places: best S/N %.2f; 200 shifted clouds median %.2f max %.2f p %.4f'%(len(P0),z0,np.median(c),c.max(),(1+(c>=z0).sum())/201),'%.0f s'%(time.time()-t))
