from sclean import *; from scipy.optimize import minimize
f=np.load(post); P=tpath(f,w,t,s); N=np.load(d/'N.npy',mmap_mode='r'); D=np.load(d/'D.npy',mmap_mode='r'); ok=np.isfinite(P).all((1,2)); f=f[ok];P=P[ok]; X0=np.array(eval(sys.argv[6])); k_=np.argsort(np.hypot(*(P[:,T//2]-X0).T))[:60]; tau=(t-t[T//2])/12
def g0(p,B): return zpath(N,D,(B+p[:2]+np.outer(tau,p[2:4])+np.outer(tau**2,p[4:6]))[None])[0][0]/1.05
G=16; grp=(np.arange(T)*G//T).astype('i4')
def g(p,B):
    Q=(B+p[:2]+np.outer(tau,p[2:4])+np.outer(tau**2,p[4:6]))[None]; aa,bb=direct(N,D,Q[...,0],Q[...,1],grp,G,UN,UD); z=np.minimum(aa/np.sqrt(np.maximum(bb,1e-3)),5.); return float((z*np.sqrt(bb)).sum()/np.sqrt(max(bb.sum(),1e-3)))
best=max(((g(np.r_[X0-P[i,T//2],0,0,0,0],P[i]),i) for i in k_)); i=best[1]; B=P[i]; p=np.r_[X0-B[T//2],0,0,0,0]
for st in (1.5,.8,.4): 
    r=minimize(lambda q:-g(np.r_[q,0,0],B),p[:4],method='Nelder-Mead',options=dict(initial_simplex=np.vstack([p[:4],p[:4]+np.diag([st]*4)]),maxiter=600)); p=np.r_[r.x,0,0]
print('refined z %.2f'%-r.fun,'offset from predicted orbit path px',p.round(2),'(linear, quadratic over 12 d)')
Q=B+p[:2]+np.outer(tau,p[2:4])+np.outer(tau**2,p[4:6]); np.save(d/'track.npy',Q)
seg=np.array_split(np.arange(T),8)
for q in seg:
    u=np.full_like(Q,-99); u[q]=Q[q]; z,wt=zpath(N,D,u[None]); print('  seg day %.1f z %.1f weight %.0f'%(t[q].mean()-t[T//2],z[0],wt[0]))
c0=known.sky2unit(*[np.array([v]) for v in w.all_pix2world([Q[T//2]],0)[0]])[:,0]; ob=known.tess(s); ts=t.copy()
for _ in range(3): ts=t-ob(ts)@c0/C
j=[q[len(q)//2] for q in seg]; sk=w.all_pix2world(Q[j],0); json.dump([[float(ts[a]),float(b[0]),float(b[1])] for a,b in zip(j,sk)],open(W+f'track_s{s}.json','w')); print('mid',Time(ts[T//2]+2457000,format='jd').iso,w.all_pix2world([Q[T//2]],0))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
h=15; fig,ax=plt.subplots(1,3,figsize=(15,5)); V=Q[:,None,None]+np.stack(np.meshgrid(np.arange(-h,h+1),np.arange(-h,h+1)),-1)[None]
for a,sel,n in zip(ax,(slice(None),slice(0,T//2),slice(T//2,T)),('all','first half','second half')):
    im=np.array([[zpath(N[sel] if n!='all' else N,D[sel] if n!='all' else D,np.zeros((1,1,2)))[0][0]*0 for _ in range(1)]]) if False else None
    U=np.full((( 2*h+1)**2,T,2),-99.); G=V.reshape(T,-1,2).transpose(1,0,2); U[:,sel]=G[:,sel]; z,_=zpath(N,D,U); a.imshow(z.reshape(2*h+1,2*h+1),origin='lower',extent=(-h-.5,h+.5)*2,vmin=-3,vmax=12); a.set_title(f'S{s} {n} max {z.max():.1f}')
plt.savefig(f's{s}.png',dpi=60)
