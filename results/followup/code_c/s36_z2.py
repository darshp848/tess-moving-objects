"""Test 2 of the rule file. Results are saved after each control so that a stopped run can go on."""
from s36_zfit import *
import time
R=[r for r in json.load(open(W+'zl_season.json')) if r['info']<33554432 and r['maglim']>=19.0]; c1=np.load(W+'ch1.npy'); Q=c1[np.random.default_rng(3).choice(len(c1),1500)]
I=Set([r for r in json.load(open(W+'zl60.json')) if abs(r['day'])<=32 and r['info']<33554432 and r['maglim']>=19.0],np.load(W+'cloud.npy'))
o=[r for r in R if -72<=r['day']<-32 or 32<r['day']<=62]; E=zs.offs(Q,o); G=[];k=[]; F0=1e4   # images kept in half precision, scaled by F0 (phi) and its root (psi), to stay below 0.8 GB
h=[int(np.ceil(np.percentile(np.abs(e).max(0),98))+105) for e in E]; print(len(o),'images, half sizes',min(h),max(h),'memory MB %.0f'%(sum((2*x+1)**2*8 for x in h)/1e6),flush=True)
for r,x in zip(o,h): 
    g=zs.cut(r,x); 
    if g.ndim==3: G.append(np.array([g[0]*F0**.5,g[1]*F0],'f2')); k.append((r,x))
O=object.__new__(Set); O.rows=[a for a,_ in k]; O.n=len(k); O.dropped=len(o)-len(k); O.h=np.array([x for _,x in k]); O.off=np.r_[0,np.cumsum([g.size for g in G])][:-1]; O.phi=np.array([np.median(g[1]) for g in G])/F0; O.eps=[orb.obs(r['mjd']+r['exptime']/172800,'ztf') for r in O.rows]; O.f=np.array([link.frame_at(r['ra'],r['dec']) for r in O.rows]); O.day=np.array([r['day'] for r in O.rows])
O.buf=np.empty(sum(g.size for g in G),'f2')
for i,q in enumerate(O.off): O.buf[q:q+G[i].size]=G[i].ravel(); G[i]=None
del G; _ab=O.ab; O.ab=lambda E,N,s=(0,0):[v/f for v,f in zip(_ab(E,N,s),(F0**.5,F0))]
dep=25-2.5*np.log10(5/np.sqrt(O.phi.sum())); print('used',O.n,'dropped',O.dropped,'stack depth %.2f'%dep,'inside depth %.2f'%(25-2.5*np.log10(5/np.sqrt(I.phi.sum()))),flush=True)
bef=O.day<0
def stat(sh,seed,src=None,steps=160):
    dx=np.where(bef,sh[0],sh[2]); dy=np.where(bef,sh[1],sh[3])
    def lp(P):
        l=np.full(len(P),-1e9); zo=np.zeros(len(P)); ok=(P[:,4]>1/60)&(P[:,4]<1/6)
        if ok.any():
            p=P[ok]; zi=I.sn(p)[0]; e,n=O.en(p); a,b=O.ab(e,n,(dx,dy))
            if src is not None: a=a+src[2]*b*np.exp(-((e-src[0])**2+(n-src[1])**2)/2/1.6**2)
            z=a.sum(1)/np.sqrt(np.maximum(b.sum(1),1e-9)); zo[ok]=z; l[ok]=np.maximum(zi,0)**2/2+np.maximum(z,0)**2/2-tess_chi2(p)/2
        return l,zo
    rng=np.random.default_rng(seed); P0=c1[rng.choice(len(c1),6000)]; l,z=lp(P0); nw=96; j=np.argsort(-l)[:nw]; X,l,z=P0[j].copy(),l[j],z[j]
    for s in range(steps):
        for a,b in ((slice(0,nw//2),slice(nw//2,None)),(slice(nw//2,None),slice(0,nw//2))):
            A,B=X[a],X[b]; m=len(A)
            if s%3==2: q=np.argsort(rng.random((m,len(B))),1)[:,:2]; Y=A+rng.choice([1.,.7,.35],(m,1))*(B[q[:,0]]-B[q[:,1]]); lq=0.
            else: g=(rng.random(m)+1)**2/2; c=B[rng.integers(len(B),size=m)]; Y=c+g[:,None]*(A-c); lq=5*np.log(g)
            nl,nz=lp(Y); y=np.log(rng.random(m))<nl+lq-l[a]; X[a]=np.where(y[:,None],Y,A); l[a]=np.where(y,nl,l[a]); z[a]=np.where(y,nz,z[a])
        if s<steps*.7 and s%15==14: g=np.argsort(-l)[:nw//4]; bad=np.where(l<np.sort(l)[-nw//4]-2)[0]; X[bad]=X[rng.choice(g,len(bad))]+.4*(X[rng.choice(g,len(bad))]-X[rng.choice(g,len(bad))]); l[bad],z[bad]=lp(X[bad])
    i=l.argmax(); return float(np.sqrt(2*l[i])),float(z[i]),X[i],X
if __name__=='__main__':
    t=time.time(); b=max((stat((0,0,0,0),s) for s in (1,2,3)),key=lambda q:q[0]); np.save(W+'best2.npy',b[2]); np.save(W+'walk2.npy',b[3]); print('REAL joint %.2f outside S/N %.2f inside %.2f'%(b[0],b[1],I.sn(b[2][None])[0][0]),show(b[3]),'%.0f s'%(time.time()-t),flush=True); print(season(O,b[2],[-72,-60,-32,32,45,62]))
    f=W+'ctl2.json'; J=json.load(open(f)) if os.path.exists(f) else dict(ctl=[],inj=[]); rng=np.random.default_rng(12)
    S_=[[v for _ in range(2) for th,r in [(rng.uniform(0,6.283),rng.uniform(40,100))] for v in (r*np.cos(th),r*np.sin(th))] for _ in range(80)]; pick=c1[rng.choice(len(c1),20)]
    for i in range(len(J['ctl']),60): r=max((stat(S_[i],s) for s in (1,2,3)),key=lambda q:q[0]); J['ctl'].append(r[:2]); json.dump(J,open(f,'w')); i%10==9 and print(i+1,'controls, highest %.2f'%max(x[0] for x in J['ctl']),'%.0f s'%(time.time()-t),flush=True)
    c=np.array(J['ctl']); print('controls joint median %.2f max %.2f, outside S/N median %.2f max %.2f'%(np.median(c[:,0]),c[:,0].max(),np.median(c[:,1]),c[:,1].max()),'p %.3f'%((1+(c[:,0]>=b[0]).sum())/61),flush=True)
    for i in range(len(J['inj']),20): e,n=O.en(pick[i:i+1]); r=max((stat(S_[60+i],s,(e,n,10**(.4*(25-22.)))) for s in (1,2,3)),key=lambda q:q[0]); J['inj'].append(r[:2]); json.dump(J,open(f,'w'))
    j=np.array(J['inj']); print('artificial r 22.0: joint median %.2f, outside S/N median %.2f, above all controls %.2f'%(np.median(j[:,0]),np.median(j[:,1]),((j[:,0]>c[:,0].max())&(j[:,1]>=4)).mean()),'%.0f s'%(time.time()-t))
