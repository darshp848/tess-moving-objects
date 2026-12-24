from sclean import *
f=np.load(post)[:300]; P=tpath(f,w,t,s); N=np.load(d/'N.npy',mmap_mode='r'); D=np.load(d/'D.npy',mmap_mode='r'); G=16; grp=(np.arange(T)*G//T).astype('i4'); g=(-1,-.5,0,.5,1); rng=np.random.default_rng(5)
def stat(Q):
    a,b=direct(N,D,Q[...,0],Q[...,1],grp,G,UN,UD); z=np.minimum(a/np.sqrt(np.maximum(b,1e-3)),4.); w_=np.sqrt(np.maximum(b,0)); return (z*w_).sum(1)/np.sqrt(np.maximum(b.sum(1),1e-3)),a,b
def best(P):
    r=(-99,)
    for a in g:
        for b in g:
            z=stat(P+np.array([a,b]))[0]; i=z.argmax()
            if z[i]>r[0]: r=(z[i],i,a,b)
    return r
r=best(P); Q=P[r[1]]+np.array(r[2:]); _,a,b=stat(Q[None]); q=a[0].reshape(8,2).sum(1)/np.sqrt(np.maximum(b[0].reshape(8,2).sum(1),1e-3)); print('S/N %.2f offset %s parts %s mid %s'%(r[0],r[2:],q.round(1),Q[T//2].round(1)),'plain S/N %.2f'%(a.sum()/np.sqrt(b.sum())),'weight',b[0].round(0))
print('reversed %.2f'%best(2*P[:,T//2][:,None]-P)[0]); c=[]
for _ in range(50): rr,th=rng.uniform(15,60),rng.uniform(0,2*np.pi); c.append(best(P[::3]+rr*np.array([np.cos(th),np.sin(th)]))[0])
print('50 shifted places: max %.2f median %.2f, sorted top'%(max(c),np.median(c)),np.sort(c)[::-1][:5].round(2)); np.save(d/'track.npy',Q); q=np.array_split(np.arange(T),8); c0=known.sky2unit(*[np.array([v]) for v in w.all_pix2world([Q[T//2]],0)[0]])[:,0]; ts=t.copy()
for _ in range(3): ts=t-known.tess(s)(ts)@c0/C
j=[a[len(a)//2] for a in q]; sk=w.all_pix2world(Q[j],0); json.dump([[float(ts[a]),float(b[0]),float(b[1])] for a,b in zip(j,sk)],open(W+f'track_s{s}.json','w'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
h=15; V=np.stack(np.meshgrid(np.arange(-h,h+1),np.arange(-h,h+1)),-1).reshape(-1,2); im=stat(Q[None]+V[:,None])[0].reshape(2*h+1,2*h+1); np.save(W+f'im{s}.npy',im); plt.imshow(im,origin='lower',extent=(-h-.5,h+.5)*2,vmin=-3,vmax=9); plt.colorbar(); plt.title(f'S{s} {im.max():.1f}'); plt.savefig(W+f's{s}.png',dpi=60)
