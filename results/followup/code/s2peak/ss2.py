from sclean import *
f=np.load(post); P=tpath(f,w,t,s); fin=np.isfinite(P).all((1,2)); f=f[fin]; P=P[fin]; N=np.load(d/'N.npy',mmap_mode='r'); D=np.load(d/'D.npy',mmap_mode='r'); G=16; grp=(np.arange(T)*G//T).astype('i4')
# only orbits that touch the CCD
on=((P>5)&(P<2043)).all(2).mean(1)>.4; f=f[on]; P=P[on]; v=P[:,-1]-P[:,0]; v/=np.hypot(*v.T)[:,None]; per=np.c_[-v[:,1],v[:,0]]; g=np.arange(-6,7); wmed=None
def stat(Q,N=N,D=D):
    a,b=direct(N,D,Q[...,0],Q[...,1],grp,G,UN,UD); z=a/np.sqrt(np.maximum(b,1e-3)); w_=np.sqrt(np.maximum(b,0)); zc=np.minimum(z,4.); return (zc*w_).sum(1)/np.sqrt(np.maximum((w_**2).sum(1),1e-3)),b.sum(1),z,b
wmed=np.percentile(stat(P[:400])[1],70)
def many(P,N=N,D=D):
    best=np.full(len(P),-99.);bo=np.zeros((len(P),2));al=[]
    for a in g:
        for b in g:
            z,wt,_,_=stat(P+np.array([a,b]),N,D); ok=wt>.4*wmed; z=np.where(ok,z,-99); al.append(z[ok][::7]); k_=z>best; best[k_]=z[k_]; bo[k_]=(a,b)
    al=np.concatenate(al); return best,bo,np.median(al),1.4826*np.median(abs(al-np.median(al)))
def top(Z,P,o,n=5):
    seen=[];r=[]
    for i in np.argsort(-Z):
        x=P[i,T//2]+o[i]
        if all(np.hypot(*(x-q))>6 for q in seen): seen.append(x); r.append((i,Z[i],x))
        if len(r)>=n: break
    return r
def parts(q):
    _,_,z,b=stat(q[None]); a=(z*np.sqrt(b))[0].reshape(8,2).sum(1); e=b[0].reshape(8,2).sum(1); return (a/np.sqrt(np.maximum(e,1e-3))).round(1)
t0=time.time(); z,o,mu,sd=many(P); print('paths %d spread %.2f mean %.2f trials %d  %.0f s'%(len(P),sd,mu,len(P)*169,time.time()-t0),flush=True)
for i,q,x in top((z-mu)/sd,P,o,8): print('FORWARD z %.2f mid %.1f %.1f'%(q,*x),'rate %.2f %.2f'%tuple((P[i,-1]-P[i,0])/(t[-1]-t[0])),'parts',parts(P[i]+o[i]),{a:round(float(b[0]),2) for a,b in el(f[i][None]).items()},flush=True)
rP=2*P[:,T//2][:,None]-P; zr,or_,m_,s_=many(rP)
for i,q,x in top((zr-mu)/sd,rP,or_): print('REVERSED z %.2f mid %.1f %.1f'%(q,*x),'parts',parts(rP[i]+or_[i]),flush=True)
np.savez(d/'res.npz',z=(z-mu)/sd,o=o,mu=mu,sd=sd,on=np.where(fin)[0][on])
if (d/'inj.json').exists() and (d/'Ni.npy').exists():
    Ni=np.load(d/'Ni.npy',mmap_mode='r'); Di=np.load(d/'Di.npy',mmap_mode='r'); PA=tpath(np.load(post),w,t,s)
    for q in json.load(open(d/'inj.json')):
        Q=PA[q['i']][None]+np.array(q['dx']); a=(stat(Q,Ni,Di)[0][0]-mu)/sd; a0=(stat(Q)[0][0]-mu)/sd; print('injected mid %.0f %.0f: true path %.1f (before %.1f)'%(*Q[0,T//2],a,a0),flush=True)
for q in (-100,-80,-60,60,80,100):
    Q=P+per[:,None]*q; zc,oc,_,_=many(Q); print('SHIFTED',q,[(round(float(a[1]),2),parts(Q[a[0]]+oc[a[0]]).tolist()) for a in top((zc-mu)/sd,Q,oc,2)],flush=True)
