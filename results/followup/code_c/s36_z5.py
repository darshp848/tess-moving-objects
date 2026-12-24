"""Rule 5: many local best orbits of +-47 days followed outward. Resumable per orbit (z5_N.npz)."""
from s36_z3 import *
import shutil
MO=W+'z5_modes.npy'; t=time.time(); rng=np.random.default_rng(77); cv=np.linalg.cholesky(np.cov(c1.T)); ep=[orb.obs(MJ0+d,'geo') for d in (-47,-20,0,20,47)]
def lp(P):
    l=np.full(len(P),-1e9); ok=(P[:,4]>1/60)&(P[:,4]<1/6)
    if ok.any(): p=P[ok]; a,b=O.ab(*O.en(p)); z=a.sum(1)/np.sqrt(np.maximum(b.sum(1),1e-9)); l[ok]=np.maximum(z,0)**2/2-tess_chi2(p)/2
    return l
if not os.path.exists(MO):
    P=np.concatenate([c1,orb.cloud(24000,seed=99)]); l=np.concatenate([lp(P[i:i+2000]) for i in range(0,len(P),2000)]); j=np.argsort(-l)[:2000]; X,l=P[j].copy(),l[j]
    for s in range(260):
        Y=X+rng.choice([.5,.15,.05,.015,.005],(len(X),1))*(rng.normal(size=X.shape)@cv.T); y=lp(Y); g=y>l; X[g]=Y[g]; l[g]=y[g]
        if s%4==3:           # steps along differences of neighbours keep the path nearly fixed
            i=np.argsort(l+rng.normal(0,1,len(l))); 
    o_=np.argsort(-l); T=orb.sky(X,ep); T=T.reshape(10,-1).T*3600; M=[]
    for i in o_:
        if all(np.abs(T[i]-T[k]).max()>4 for k in M): M.append(i)
        if len(M)==40: break
    np.save(MO,np.c_[X[M],np.sqrt(2*np.maximum(l[M],0))]); print('local best orbits, values',np.sqrt(2*l[M]).round(2),'%.0f s'%(time.time()-t),flush=True)
M=np.load(MO)[:20]; R=[r for r in json.load(open(W+'zl_season.json')) if r['info']<33554432 and r['maglim']>=19.0 and abs(r['day'])>47]; B=[r for r in R if -72<=r['day']<=62]; C=[r for r in R if not -72<=r['day']<=62]; print(len(B),'images B',len(C),'images C',flush=True)
sh=[(r*np.cos(a),r*np.sin(a)) for a,r in zip(rng.uniform(0,6.283,240),rng.uniform(30,90,240))]; sh=[(float(a),float(b)) for a,b in np.random.default_rng(6).permutation(np.array(sh))]
def tr(P): return orb.sky(P,ep).reshape(10,-1).T*3600
zs.CAC=W+'zc5/'
for n,m in enumerate(M):
    f=W+f'z5_{n}.npz'
    if os.path.exists(f): continue
    os.makedirs(zs.CAC,exist_ok=True); p0=m[:6]; t0=tr(p0[None])[0]; near=lambda P:np.abs(tr(P)-t0).max(1)<8
    def climb(fun,X,steps):
        nw=len(X); l=fun(X); ch=[]
        for s in range(steps):
            for a,b in ((slice(0,nw//2),slice(nw//2,None)),(slice(nw//2,None),slice(0,nw//2))):
                A,B_=X[a],X[b]; k=len(A); g=(rng.random(k)+1)**2/2; c=B_[rng.integers(len(B_),size=k)]; Y=c+g[:,None]*(A-c); lq=5*np.log(g)
                if s%3==2: q=np.argsort(rng.random((k,len(B_))),1)[:,:2]; Y=A+rng.choice([1.,.7,.35],(k,1))*(B_[q[:,0]]-B_[q[:,1]]); lq=0.
                nl=fun(Y); y=np.log(rng.random(k))<nl+lq-l[a]; X[a]=np.where(y[:,None],Y,A); l[a]=np.where(y,nl,l[a])
            if s>=steps//2 and s%4==0: ch.append(X.copy())
        return np.concatenate(ch),X,l
    def f1(P): l=lp(P); k=l>-1e8; l[k]=np.where(near(P[k]),l[k],-1e9) if k.any() else l[k]; return l
    X=p0+.004*(rng.normal(size=(4000,6))@cv.T); X=X[near(X)]; X=np.r_[p0[None],X][:64]
    if len(X)<64: X=np.r_[X,p0+.0005*(rng.normal(size=(64-len(X),6))@cv.T)]
    chA,_,_=climb(f1,X,120); SB=Set(B,chA[rng.choice(len(chA),300)],nw=7)
    def f2(P):
        l=f1(P); k=l>-1e8
        if k.any(): a,b=SB.ab(*SB.en(P[k])); l[k]+=np.maximum(a.sum(1),0)**2/np.maximum(b.sum(1),1e-9)/2
        return l
    k=np.argsort(-f2(chA))[:64]; X=chA[k].copy(); X+=.0002*(rng.normal(size=X.shape)@cv.T); chB,X,l=climb(f2,X,160); Q=chB[rng.choice(len(chB),500)]
    e=zs.offs(Q,C); hh=int(min(320,np.ceil(np.percentile(np.abs(e).max(0),99).max()))+95); SC=Set(C,Q,half=hh,nw=7); EN=SC.en(Q); a0_,b0_=SC.ab(*EN); z=a0_.sum(1)/np.sqrt(b0_.sum(1)); c=np.array([SC.sn(None,s,EN)[0].max() for s in sh[:200]]); a,b=SC.ab(*EN,sh[200+n]); j=rng.integers(len(Q)); inj=[]
    for mag in (22.0,22.3): aa=a+10**(.4*(25-mag))*b*np.exp(-((EN[0]-EN[0][j])**2+(EN[1]-EN[1][j])**2)/2/1.6**2); inj.append((aa.sum(1)/np.sqrt(b.sum(1))).max())
    np.savez(f,z=z.max(),c=c,inj=inj,best=Q[z.argmax()],vB=np.sqrt(2*l.max()),sp=e.std(2).max(),n=SC.n,chB=chB[::4]); shutil.rmtree(zs.CAC); print(n,'value A %.2f, A+B %.2f'%(m[6],np.sqrt(2*l.max())),'C: S/N %.2f, own shifts max %.2f'%(z.max(),c.max()),'images',SB.n,SC.n,'spread %.0f half %d'%(e.std(2).max(),hh),'inj',np.round(inj,1),'%.0f s'%(time.time()-t),flush=True)
Z=[np.load(W+f'z5_{n}.npz') for n in range(len(M))]; z=np.array([q['z'] for q in Z]); c=np.array([q['c'] for q in Z]).max(0); I=np.array([q['inj'] for q in Z]); print('RULE 5: highest S/N in C %.2f (orbit %d); 200 shifted sets median %.2f max %.2f p %.4f'%(z.max(),z.argmax(),np.median(c),c.max(),(1+(c>=z.max()).sum())/201)); print('artificial r 22.0, 22.3 above the 99%% level: %.2f %.2f'%tuple((I>np.percentile(c,99)).mean(0)))
