from env import *
from scipy.optimize import least_squares
who=sys.argv[1]; dd=D if who=='peak' else Path('/dev/shm/s11/az'); h=HIT if who=='peak' else json.load(open(SC/'hit_az.json')); y0=1792 if who=='peak' else 1408
if who!='peak' and not (dd/'t_fast.json').exists():
    meta=json.load(open(dd/'meta.json')); bins=clean.groups(meta,1); T=len(bins)
    for n in ('N_fast.npy','D_fast.npy'): np.lib.format.open_memmap(dd/n,mode='w+',dtype='i1',shape=(T,2048,2048))
    np.lib.format.open_memmap(dd/'norm_fast.npy',mode='w+',dtype='f4',shape=(16,16)); clean.work((str(dd),y0,'fast','',bins,'cube.npy')); b=meta['bins']; json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in bins],open(dd/'t_fast.json','w')); (dd/'cube.npy').unlink()
from search.clib import direct
F=stack.Field(dd,'fast'); M=orbit.Model(F,h['x'],h['y']); t=F.t; Q=orbit.hit_path(F,h)
ed=np.r_[np.linspace(t[0],1609.7,6),np.linspace(1610.6,t[-1]+.01,6)]; g=np.searchsorted(ed,t,'right')-1; NG=11; bgd=np.interp(t,[x['btjd'] for x in F.meta['bins']],[x['bg'] for x in F.meta['bins']])
def measure(Q,rounds=2):
    off=np.zeros((NG,2)); sg=np.full(NG,9.); sn=np.zeros(NG)
    k=np.arange(-14,15)*.12; X,Y=[a.ravel() for a in np.meshgrid(k,k)]
    a,w=direct(F.N,F.D,Q[None,:,0]+X[:,None],Q[None,:,1]+Y[:,None],g.astype('i4'),NG,clean.UN,clean.UD); fl=[]
    for i in range(NG):
        if w[:,i].mean()<8: fl.append(np.nan); continue
        s=a[:,i]/np.sqrt(w[:,i])/.9165; j=s.argmax(); sn[i]=s[j]; q=(X-X[j])**2+(Y-Y[j])**2<.65**2; A=np.c_[np.ones(q.sum()),X[q],Y[q],X[q]**2,X[q]*Y[q],Y[q]**2]; c=np.linalg.lstsq(A,s[q],rcond=None)[0]; H=np.array([[2*c[3],c[4]],[c[4],2*c[5]]]); p=np.linalg.solve(H,-c[1:3]); fl.append(a[j,i]/w[j,i])
        if np.hypot(*p)<1.6 and s[j]>4: off[i]=p; sg[i]=1/np.sqrt(max(-np.trace(H)/2*s[j],1e-3))
    return off,sg,sn
off,sg,sn=measure(Q); tm=np.array([t[g==i].mean() if (g==i).any() else np.nan for i in range(NG)]); ok=sg<5
print('segments',[(round(a,1),round(float(s),1),np.round(o,2).tolist(),round(float(e),2),round(float(np.median(bgd[g==i])),0)) for i,(a,s,o,e) in enumerate(zip(tm,sn,off,sg))])
np.savez(SC/f'seg_{who}.npz',tm=tm,off=off,sg=sg,sn=sn)
def seg(P): p=M.path(P)-Q; return np.stack([[p[k][g==i].mean(0) for i in np.where(ok)[0]] for k in range(len(P))])
err=np.hypot(sg[ok],.05)[:,None]; tgt=off[ok]
nm=tm[ok]; print('  delta: chi2 of',2*ok.sum(),'numbers, best over radial speed (|vr| inside escape), i, e, chi2 orbit1, orbit2, residuals x|y in px')
best=[]
for d in np.r_[5:22:1.] if who=='peak' else np.r_[5:20:1.]:
    r0=np.linalg.norm(M.R0+d*M.n); res=[]
    for vr in np.linspace(-1,1,9)*np.sqrt(2*orbit.GM/r0)/d:
        p,_=M.match(Q,np.array([np.log(d)]),np.array([vr])); p=p[0]; sc=np.array([1e-4,1e-4,1e-5,1e-5])
        def f(q): z=p.copy(); z[:4]+=q*sc; return ((seg(z[None])[0]-tgt)/err).ravel()
        r=least_squares(f,np.zeros(4),method='lm',max_nfev=30); z=p.copy(); z[:4]+=r.x*sc; X,V=M.state(z[None]); b=(V*V).sum()<2*orbit.GM/np.linalg.norm(X); e=orbit.elements(X,V); res.append((not b,2*r.cost,e['i'][0],e['e'][0],e['a'][0],r.fun.reshape(-1,2)))
    b=min(res,key=lambda v:(v[0],v[1])); o=nm<1610; print(f'  {d:5.1f} chi2 {b[1]:7.1f}{" (unbound)" if b[0] else ""} i {b[2]:.0f} e {b[3]:.2f} a {b[4]:.1f}  orbit1 {(b[5][o]**2).sum():.1f} orbit2 {(b[5][~o]**2).sum():.1f} | ',np.round((b[5]*err).T,2).tolist() if d in (8,9,12,16) else '',flush=True)
