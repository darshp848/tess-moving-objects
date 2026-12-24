from sclean import *
f=np.load(post); P=tpath(f,w,t,s); fin=np.isfinite(P).all((1,2)); f=f[fin]; P=P[fin]; N=np.load(d/'N.npy',mmap_mode='r'); D=np.load(d/'D.npy',mmap_mode='r')
v=P[:,-1]-P[:,0]; v/=np.hypot(*v.T)[:,None]; per=np.c_[-v[:,1],v[:,0]]; rate=np.hypot(*(P[:,-1]-P[:,0]).T)/(t[-1]-t[0]); mid=P[:,T//2]; print('paths',len(P),'rate px/day',np.percentile(rate,[0,50,100]).round(2),'cloud at mid x',np.percentile(mid[:,0],[1,50,99]).round(0),'y',np.percentile(mid[:,1],[1,50,99]).round(0))
from scipy.spatial import cKDTree
al=mid[:,0]; tr=np.sort((mid-mid.mean(0))@np.linalg.svd(mid-mid.mean(0),full_matrices=False)[2][0]); print('largest gap along the cloud, inner 98%%: %.1f px'%np.diff(tr[30:-30]).max())
wmed=np.percentile(zpath(N,D,P[:400])[1],70); g=np.arange(-6,7)
def many(P,N=N,D=D):
    best=np.full(len(P),-99.);bo=np.zeros((len(P),2));al=[]
    for a in g:
        for b in g:
            z,wt=zpath(N,D,P+np.array([a,b])); ok=wt>.4*wmed; z=np.where(ok,z,-99); al.append(z[ok][::7]); k_=z>best; best[k_]=z[k_]; bo[k_]=(a,b)
    al=np.concatenate(al); return best,bo,np.median(al),1.4826*np.median(abs(al-np.median(al)))
z,o,mu,sd=many(P); Zf=(z-mu)/sd; print('spread %.2f mean %.2f trials %d, share of orbits with data %.2f'%(sd,mu,len(P)*169,(z>-99).mean()))
def top(Z,P,o,n=6):
    seen=[];r=[]
    for i in np.argsort(-Z):
        x=P[i,T//2]+o[i]
        if all(np.hypot(*(x-q))>6 for q in seen): seen.append(x); r.append((i,Z[i],x))
        if len(r)>=n: break
    return r
for i,q,x in top(Zf,P,o): print('FORWARD z %.2f mid x %.1f y %.1f rate %.2f %.2f'%(q,*x,*((P[i,-1]-P[i,0])/(t[-1]-t[0]))),o[i],{a:round(float(b[0]),2) for a,b in el(f[i][None]).items()})
rP=2*P[:,T//2][:,None]-P; zr,or_,m_,s_=many(rP)
for i,q,x in top((zr-mu)/sd,rP,or_): print('REVERSED z %.2f mid x %.1f y %.1f'%(q,*x))
for q in (-100,-80,-60,60,80,100):
    Q=P+per[:,None]*q; zc,oc,_,_=many(Q); print('SHIFTED',q,[round(a[1],2) for a in top((zc-mu)/sd,Q,oc,3)],flush=True)
np.savez(d/'res.npz',z=Zf,o=o,mu=mu,sd=sd)
if (d/'inj.json').exists():
    Ni=np.load(d/'Ni.npy',mmap_mode='r'); Di=np.load(d/'Di.npy',mmap_mode='r'); PA=tpath(np.load(post),w,t,s)
    for q in json.load(open(d/'inj.json')):
        Q=PA[q['i']][None]+np.array(q['dx']); a,wt=zpath(Ni,Di,Q); a0,_=zpath(N,D,Q); near=np.hypot(*(P[:,T//2]-Q[0,T//2]).T)<25; bz=many(P[near],Ni,Di)[0].max() if near.any() else np.nan; print('injected at %.0f %.0f: true path z %.1f (before %.1f), found nearby %.1f, weight %.2f'%(*Q[0,T//2],(a[0]-mu)/sd,(a0[0]-mu)/sd,(bz-mu)/sd,wt[0]/wmed))
