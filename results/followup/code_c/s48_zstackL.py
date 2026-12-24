"""s21_zstack.py LIST DAY0 DAY1 LABEL [INJ,INJ,..] [CLOUD]: ZTF difference images stacked over the orbit cloud. Rule 1 of the rule file.
Matched filter as in tools/b/ztf_stack.py (load). Each image has its own margin and is kept in half precision, so memory stays below 0.6 GB."""
import s48_orbL as orb,sys,os,json,time,numpy as np; import ztf_stack as Z
from numba import njit; from concurrent.futures import ThreadPoolExecutor
REG=12; NC=6; INN=REG*(2*NC+1); CAC=orb.W+'zc/'; os.makedirs(CAC,exist_ok=True)
def offs(P,rows):
    S=orb.sky(P,[orb.obs(r['mjd']+r['exptime']/172800,'ztf') for r in rows]); out=[]
    for r,s in zip(rows,S):
        m=np.median(s,1); r['ra'],r['dec']=map(float,m); out.append(np.stack([(s[0]-m[0])*np.cos(np.radians(m[1])),s[1]-m[1]])*3600)
    return np.array(out)          # image, axis, orbit
def cut(r,half):
    f=CAC+r['image'][:-12]+f"_{r['ra']:.4f}_{r['dec']:.4f}_{half}.npy"
    if os.path.exists(f): return np.load(f)
    try: a,b=Z.load(r,r['ra'],r['dec'],half)
    except Exception as e: q=np.array([str(e)[:70]])
    else:
        s=a/np.sqrt(np.maximum(b,1e-12)); g=b>.3*np.median(b[b>0]) if (b>0).any() else b>0; n=1.48*np.median(abs(s[g])) if g.any() else 0
        if g.mean()<.3: q=np.array(['mostly blank'])
        elif not .6<n<1.6: q=np.array([f'noise scale {n:.2f}'])
        else: m=abs(s)>8*n; q=np.array([np.where(m,0,a/n**2),np.where(m,0,b/n**2)],'f4')
    np.save(f+'.tmp.npy',q); os.rename(f+'.tmp.npy',f); return q
@njit(fastmath=True,cache=True)
def stack(buf,off,w,sx,sy,pad,n,sn,bt):
    """buf: all images one after the other; psi then phi. Best S/N over tracks at each of n x n places."""
    a=np.empty(n,np.float32); b=np.empty(n,np.float32)
    for y in range(n):
        for t in range(sx.shape[0]):
            a[:]=0; b[:]=0
            for f in range(sx.shape[1]):
                W=n+2*pad[f]; o=off[f]+(y+pad[f]+sy[t,f])*W+pad[f]+sx[t,f]; o2=o+W*W
                for x in range(n): a[x]+=buf[o+x]*w[f]; b[x]+=buf[o2+x]*w[f]
            for x in range(n):
                if b[x]>0:
                    v=a[x]/np.sqrt(b[x])
                    if v>sn[y,x]: sn[y,x]=v; bt[y,x]=t
def run(rows,P,label,inject=(),ninj=20,maxt=20000,log=print):
    E=offs(P,rows); rows=[dict(r) for r in rows]; pad=np.array([int(np.ceil(abs(e).max()))+2 for e in E]); t0=time.time()
    with ThreadPoolExecutor(5) as ex: G=list(ex.map(lambda i:(lambda g:float(np.median(g[1])) if g.ndim==3 else str(g[0]))(cut(rows[i],INN+int(pad[i]))),range(len(rows))))      # images stay on disk until they go into one buffer
    ok=[i for i,g in enumerate(G) if isinstance(g,float)]; why=[(rows[i]['image'][:40],g) for i,g in enumerate(G) if isinstance(g,str)]
    log(label,len(ok),'images used of',len(rows),'dropped',why[:40],'%.0f s'%(time.time()-t0),flush=True)
    full=rows; ph0=pad; phi=np.array([G[i] for i in ok]); rows=[rows[i] for i in ok]; pad=pad[ok]; E=E[ok]; n=2*INN+1; f_=np.minimum(1,.15*phi.sum()/phi).astype('f4') if len(ok)>7 else np.ones(len(ok),'f4')
    sz=[(n+2*p)**2*2 for p in pad]; off=np.r_[0,np.cumsum(sz)][:-1]; buf=np.empty(sum(sz),'f4')
    for i,o,s in zip(ok,off,sz): buf[o:o+s]=cut(full[i],INN+int(ph0[i])).ravel()
    del G; Q=np.rint(E/1.5).astype(int)*3//2; T=np.unique(np.concatenate([Q[:,0],Q[:,1]]).T,axis=0); nT=len(T)
    if nT>maxt: T=T[np.random.default_rng(0).choice(nT,maxt,replace=False)]
    m=len(ok); sx=T[:,:m].astype(np.int64); sy=T[:,m:].astype(np.int64); sx=np.clip(sx,-pad,pad); sy=np.clip(sy,-pad,pad)
    log('  tracks',nT,'used',len(T),'memory of images %.0f MB'%(buf.nbytes/1e6),'margins',pad.min(),pad.max(),flush=True)
    sn=np.full((n,n),-99,'f4'); bt=np.zeros((n,n),np.int32); stack(buf,off,f_,sx,sy,pad,n,sn,bt); log('  stacked %.0f s'%(time.time()-t0),flush=True)
    k=np.arange(-REG,REG+1); yy,xx=np.meshgrid(k,k,indexing='ij'); dk=xx**2+yy**2<=REG**2; best={}
    for j in range(-NC,NC+1):
        for i in range(-NC,NC+1):
            y,x=INN+2*REG*j,INN+2*REG*i; q=np.where(dk,sn[y-REG:y+REG+1,x-REG:x+REG+1],-99); u=np.unravel_index(q.argmax(),q.shape); best[i,j]=(float(q[u]),y-REG+u[0],x-REG+u[1])
    on=best.pop((0,0)); of=np.array([b[0] for b in best.values()]); pv=lambda v:float((1+(of>=v).sum())/(1+len(of))); t=bt[on[1],on[2]]
    ix=np.array([(on[1]+p+sy[t,i])*(n+2*p)+on[2]+p+sx[t,i] for i,p in enumerate(pad)]); a=buf[off+ix]; b=buf[off+ix+(n+2*pad)**2]; e=np.abs(E-np.stack([sx[t],sy[t]],1)[:,:,None]).max((0,1)); jb=int(e.argmin())
    mg=lambda A,B:round(float(25-2.5*np.log10(max(A/max(B,1e-9),1e-9))),2); s1=a/np.sqrt(np.maximum(b,1e-9)); fl=np.array([r['filt'] for r in rows]); dd=np.array([r['day'] for r in rows]); cut3=np.array_split(np.argsort(dd),4)
    out=dict(label=label,images=m,filters={q:int((fl==q).sum()) for q in ('zg','zr','zi')},sn=round(on[0],2),p=round(pv(on[0]),4),ctrl_median=round(float(np.median(of)),2),ctrl_max=round(float(of.max()),2),offset_EN=[int(on[2]-INN),int(on[1]-INN)],r_mag=mg(a.sum(),b.sum()),
      by_filter={q:[round(float(a[fl==q].sum()/np.sqrt(max(b[fl==q].sum(),1e-9))),1),mg(a[fl==q].sum(),b[fl==q].sum())] for q in ('zg','zr') if (fl==q).any()},quarters=[round(float(a[c].sum()/np.sqrt(max(b[c].sum(),1e-9))),1) for c in cut3],odd_even=[round(float(a[c::2].sum()/np.sqrt(b[c::2].sum())),1) for c in (0,1)],
      depth5=round(float(25-2.5*np.log10(5/np.sqrt((phi*f_).sum()))),2),top_weight=round(float(np.sort(b)[::-1][:5].sum()/b.sum()),2),highest_single=[(rows[i]['image'][4:40],round(float(s1[i]),1)) for i in np.argsort(-s1)[:4]],orbit={q:round(float(v[0]),2) for q,v in orb.els(P[jb:jb+1]).items()},orbit_index=jb)
    log(json.dumps(out),flush=True); out['injected']={}; rng=np.random.default_rng(7)
    for mag in inject:           # sources on random orbits of the cloud, placed at the 168 control regions (one at a time)
        res=[]; h=REG+4
        for _ in range(ninj):
            i,j=0,0
            while i==0 and j==0: i,j=rng.integers(-NC+1,NC,2)
            t=rng.integers(P.shape[0]); dx,dy=rng.uniform(-6,6,2); cy,cx=INN+2*REG*j,INN+2*REG*i; ns=2*h+1; o2=[];p2=[]; B=[]
            for f in range(m):
                p=pad[f]; Wd=n+2*p; A=buf[off[f]:off[f]+2*Wd*Wd].reshape(2,Wd,Wd); s=A[:,cy-h:cy+h+2*p+1,cx-h:cx+h+2*p+1].copy(); g=np.arange(-h-p,h+p+1); prof=np.exp(-((g[:,None]-dy-E[f,1,t])**2+(g[None]-dx-E[f,0,t])**2)/2/1.6**2).astype('f4'); s[0]+=10**(.4*(25-mag))*s[1]*prof; B.append(s.ravel())
            bz=np.r_[0,np.cumsum([len(q) for q in B])][:-1]; S_=np.full((ns,ns),-99,'f4'); stack(np.concatenate(B),bz,f_,sx,sy,pad,ns,S_,np.zeros((ns,ns),np.int32)); res.append(float(np.where(dk,S_[4:-4,4:-4],-99).max()))
        out['injected'][str(mag)]=dict(median_sn=round(float(np.median(res)),1),found=round(float(np.mean([pv(v)<.01 and v>=5 for v in res])),2)); log('  injected r',mag,out['injected'][str(mag)],'%.0f s'%(time.time()-t0),flush=True)
    np.savez(orb.W+f'zs_{label}.npz',sn=sn,ctrl=of,track=np.stack([sx[t0 if 0 else bt[on[1],on[2]]],sy[bt[on[1],on[2]]]]),a=a,b=b,day=dd); json.dump(out,open(orb.W+f'zs_{label}.json','w')); return out
def cloud0(n,seed=11):
    """Cloud without the rigid position error (that is the search over shifts)."""
    s=orb.trk['line']['sigma_pos']; orb.trk['line']['sigma_pos']=1e-3
    try: return orb.cloud(n,seed)
    finally: orb.trk['line']['sigma_pos']=s
if __name__=='__main__':
    R=json.load(open(orb.W+sys.argv[1])); lo,hi=map(float,sys.argv[2:4]); inj=[float(v) for v in sys.argv[5].split(',') if v] if len(sys.argv)>5 else []
    P=cloud0(4000); st=orb.sky(P,[orb.obs(orb.T0-2400000.5+d,'ztf') for d in (lo,hi)]); keep=np.ones(len(P),bool)
    for s in st:               # leave out the outermost 1.5% so that the margins stay small
        q=np.stack([s[0]-np.median(s[0]),s[1]-np.median(s[1])]); u=np.sqrt(np.einsum('in,ij,jn->n',q,np.linalg.inv(np.cov(q)),q)); keep&=u<np.percentile(u,98.5)
    P=P[keep]; print('orbits',len(P)); np.save(orb.W+f'zp_{sys.argv[4]}.npy',P)
    R=[r for r in R if lo<=r['day']<=hi and r['info']<33554432 and r['maglim']>=19.0]; run(R,P,sys.argv[4],inj)
