"""Test 3 of the rule file: one free orbit over the whole TESS cloud, all ZTF images within 47 days."""
from s36_zfit import *
import time
c1=np.concatenate([orb.cloud(12000,seed=21),np.load(W+'cloud.npy')]); Q=c1[np.random.default_rng(3).choice(len(c1),1500)]
o=[r for r in json.load(open(W+'zl_season.json')) if r['info']<33554432 and r['maglim']>=19.0 and abs(r['day'])<=47]; E=zs.offs(Q,o); G=[];k=[]; F0=1e4
h=[int(np.ceil(np.percentile(np.abs(e).max(0),98))+105) for e in E]; print(len(o),'images, half sizes',min(h),max(h),'memory MB %.0f'%(sum((2*x+1)**2*4 for x in h)/1e6),flush=True)
for r,x in zip(o,h): 
    g=zs.cut(r,x); 
    if g.ndim==3: G.append(np.array([g[0]*F0**.5,g[1]*F0],'f2')); k.append((r,x))
O=object.__new__(Set); O.rows=[a for a,_ in k]; O.n=len(k); O.dropped=len(o)-len(k); O.h=np.array([x for _,x in k]); O.off=np.r_[0,np.cumsum([g.size for g in G])][:-1]; O.phi=np.array([np.median(g[1]) for g in G])/F0; O.eps=[orb.obs(r['mjd']+r['exptime']/172800,'ztf') for r in O.rows]; O.f=np.array([link.frame_at(r['ra'],r['dec']) for r in O.rows]); O.day=np.array([r['day'] for r in O.rows])
O.buf=np.empty(sum(g.size for g in G),'f2')
for i,q in enumerate(O.off): O.buf[q:q+G[i].size]=G[i].ravel(); G[i]=None
del G; _ab=O.ab; O.ab=lambda E,N,s=(0,0):[v/f for v,f in zip(_ab(E,N,s),(F0**.5,F0))]
if __name__!='x': print('used',O.n,'dropped',O.dropped,'stack depth %.2f'%(25-2.5*np.log10(5/np.sqrt(O.phi.sum()))),flush=True)
def stat(sh,seed,src=None,steps=160):
    def lp(P):
        l=np.full(len(P),-1e9); zo=np.zeros(len(P)); ok=(P[:,4]>1/60)&(P[:,4]<1/6)
        if ok.any():
            p=P[ok]; e,n=O.en(p); a,b=O.ab(e,n,sh)
            if src is not None: a=a+src[2]*b*np.exp(-((e-src[0])**2+(n-src[1])**2)/2/1.6**2)
            z=a.sum(1)/np.sqrt(np.maximum(b.sum(1),1e-9)); zo[ok]=z; l[ok]=np.maximum(z,0)**2/2-tess_chi2(p)/2
        return l,zo
    rng=np.random.default_rng(seed); P0=c1[rng.permutation(len(c1))[:12000]]; q=[lp(P0[i:i+2000]) for i in range(0,len(P0),2000)]; l=np.concatenate([x[0] for x in q]); z=np.concatenate([x[1] for x in q]); nw=96; j=np.argsort(-l)[:nw]; X,l,z=P0[j].copy(),l[j],z[j]
    for s in range(steps):
        for a,b in ((slice(0,nw//2),slice(nw//2,None)),(slice(nw//2,None),slice(0,nw//2))):
            A,B=X[a],X[b]; m=len(A)
            if s%3==2: q=np.argsort(rng.random((m,len(B))),1)[:,:2]; Y=A+rng.choice([1.,.7,.35],(m,1))*(B[q[:,0]]-B[q[:,1]]); lq=0.
            else: g=(rng.random(m)+1)**2/2; c=B[rng.integers(len(B),size=m)]; Y=c+g[:,None]*(A-c); lq=5*np.log(g)
            nl,nz=lp(Y); y=np.log(rng.random(m))<nl+lq-l[a]; X[a]=np.where(y[:,None],Y,A); l[a]=np.where(y,nl,l[a]); z[a]=np.where(y,nz,z[a])
        if s<steps*.7 and s%15==14: g=np.argsort(-l)[:nw//4]; bad=np.where(l<np.sort(l)[-nw//4]-2)[0]; X[bad]=X[rng.choice(g,len(bad))]+.4*(X[rng.choice(g,len(bad))]-X[rng.choice(g,len(bad))]); l[bad],z[bad]=lp(X[bad])
    i=l.argmax(); return float(np.sqrt(2*l[i])),float(z[i]),X[i],X
if __name__=='__main__':
    t=time.time(); b=max((stat((0,0),s) for s in (1,2,3)),key=lambda q:q[0]); np.save(W+'best3.npy',b[2]); np.save(W+'walk3.npy',b[3]); print('REAL value %.2f S/N %.2f'%b[:2],show(b[3]),'%.0f s'%(time.time()-t),flush=True); print(season(O,b[2],[-47,-32,-16,0,16,32,47]),flush=True)
    f=W+'ctl3.json'; J=json.load(open(f)) if os.path.exists(f) else dict(ctl=[]); rng=np.random.default_rng(13); S_=[(r*np.cos(th),r*np.sin(th)) for th,r in zip(rng.uniform(0,6.283,120),rng.uniform(30,100,120))]; pick=c1[rng.choice(len(c1),45)]
    for i in range(len(J['ctl']),60): J['ctl'].append(max((stat(S_[i],s)[:2] for s in (1,2,3)))); json.dump(J,open(f,'w')); i%10==9 and print(i+1,'controls, highest %.2f'%max(x[0] for x in J['ctl']),'%.0f s'%(time.time()-t),flush=True)
    c=np.array(J['ctl']); print('controls median %.2f max %.2f p %.3f'%(np.median(c[:,0]),c[:,0].max(),(1+(c[:,0]>=b[0]).sum())/61),flush=True)
    for n_,mag in enumerate((22.0,22.3,22.6)):
        L=J.setdefault(str(mag),[])
        for i in range(len(L),15): e,n=O.en(pick[15*n_+i][None]); L.append(max(stat(S_[60+15*n_+i],s,(e,n,10**(.4*(25-mag))))[:2] for s in (1,2,3))); json.dump(J,open(f,'w'))
        j=np.array(L); print('artificial r',mag,'value median %.2f'%np.median(j[:,0]),'above all controls %.2f'%(j[:,0]>c[:,0].max()).mean(),'above the real value %.2f'%(j[:,0]>b[0]).mean(),'%.0f s'%(time.time()-t),flush=True)
