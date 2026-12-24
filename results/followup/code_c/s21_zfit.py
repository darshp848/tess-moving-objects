"""One orbit through ZTF cutouts: S/N surface times the TESS track, sampled. Functions used by the next scripts."""
import s21_orb as orb,json,os,sys,numpy as np; from s21_orb import link,D,T0,W
import s21_zstack as zs; from numba import njit; from concurrent.futures import ThreadPoolExecutor
MJ0=T0-2400000.5
@njit(cache=True)
def many(P,F,o0,t0,ts,ob,tg0,G,M):
    out=np.empty((P.shape[0],ts.size,3))
    for i in range(P.shape[0]): out[i]=link.model(P[i],F,o0,t0,ts,ob,tg0,G,M)
    return out
def places(P,eps):
    """unit vectors (orbit, epoch, 3); eps as from orb.obs"""
    j=np.array([e[0] for e in eps],float); o=np.array([e[1] for e in eps]); s=np.argsort(j); u=many(np.ascontiguousarray(P),D.F,D.o0,T0,j[s],o[s],orb.TG[0],orb.PG,link.MASS); r=np.empty_like(u); r[:,s]=u; return r
class Set:
    """Cutouts (psi, phi) with centre places; sampled bilinearly at the places of orbits."""
    def __init__(s,rows,P,half=None,nw=5):
        """rows: image rows; cutouts centred on the median of cloud P"""
        E=zs.offs(P,rows); h=[int(half or max(40,np.ceil(np.percentile(np.hypot(*e),99.5))+12)) for e in E]
        with ThreadPoolExecutor(nw) as ex: G=list(ex.map(lambda i:zs.cut(rows[i],h[i]),range(len(rows))))
        k=[i for i,g in enumerate(G) if g.ndim==3]; s.rows=[rows[i] for i in k]; s.n=len(k); s.dropped=len(rows)-s.n; s.h=np.array([h[i] for i in k]); s.setup([G[i] for i in k])
    def setup(s,G):
        s.G=G; s.off=np.r_[0,np.cumsum([g.size for g in G])][:-1]; s.buf=np.concatenate([g.ravel() for g in G]); s.eps=[orb.obs(r['mjd']+r['exptime']/172800,'ztf') for r in s.rows]
        s.ra=np.array([r['ra'] for r in s.rows]); s.dec=np.array([r['dec'] for r in s.rows]); s.day=np.array([r['day'] for r in s.rows]); s.phi=np.array([np.median(g[1]) for g in G]); s.f=np.array([orb.link.frame_at(a,b) for a,b in zip(s.ra,s.dec)]); s.filt=np.array([r['filt'] for r in s.rows])
    def sub(s,m):
        q=object.__new__(Set); i=np.where(m)[0]; q.rows=[s.rows[k] for k in i]; q.n=len(i); q.h=s.h[i]; q.dropped=0; q.setup([s.G[k] for k in i]); return q
    def en(s,P):
        u=places(P,s.eps); z=np.einsum('nej,ej->ne',u,s.f[:,2]); z=np.where(z<.5,1e-3,z); return np.einsum('nej,ej->ne',u,s.f[:,0])/z*link.AS,np.einsum('nej,ej->ne',u,s.f[:,1])/z*link.AS
    def ab(s,E,N,o=(0,0)):
        x=E+o[0]+s.h; y=N+o[1]+s.h; w=2*s.h+1; ok=(x>0)&(x<w-1)&(y>0)&(y<w-1); x=np.where(ok,x,0); y=np.where(ok,y,0); i=x.astype(int); j=y.astype(int); a=x-i; b=y-j; q=s.off+j*w+i; L=s.buf; r=[]
        for d in (0,w*w): r.append(((1-b)*((1-a)*L[q+d]+a*L[q+d+1])+b*((1-a)*L[q+d+w]+a*L[q+d+w+1]))*ok)
        return r
    def sn(s,P,o=(0,0),EN=None):
        E,N=EN if EN is not None else s.en(P); a,b=s.ab(E,N,o); return a.sum(1)/np.sqrt(np.maximum(b.sum(1),1e-9)),a.sum(1),b.sum(1)
def tess_chi2(P,wide=1.): 
    out=np.empty(len(P))
    for i,p in enumerate(P): r=D.res(p); out[i]=(r[:-2]@r[:-2])/wide**2+r[-1]**2
    return out
def logp(P,S,wide=1.,extra=None):
    ok=(P[:,4]>1/60)&(P[:,4]<1/6); l=np.full(len(P),-1e9); z=np.zeros(len(P))
    if ok.any(): z[ok]=S.sn(P[ok])[0]; l[ok]=np.maximum(z[ok],0)**2/2-tess_chi2(P[ok],wide)/2-4*np.log(P[ok][:,4])*0+(extra(P[ok]) if extra else 0)
    return l,z
def sample(S,P0,steps=200,nw=96,seed=1,wide=1.,extra=None,log=print):
    """affine-invariant sampler, start from the best of P0. Returns walkers, S/N, a chain from the second half."""
    rng=np.random.default_rng(seed); l,z=logp(P0,S,wide,extra); k=np.argsort(-l)[:nw]; X,l,z=P0[k].copy(),l[k],z[k]; ch=[]
    for s in range(steps):
        for a,b in ((slice(0,nw//2),slice(nw//2,None)),(slice(nw//2,None),slice(0,nw//2))):
            A,B=X[a],X[b]; m=len(A)
            if s%3==2: j=np.argsort(rng.random((m,len(B))),1)[:,:2]; Y=A+rng.choice([1.,.7,.35],(m,1))*(B[j[:,0]]-B[j[:,1]]); lq=0.
            else: g=(rng.random(m)+1)**2/2; o=B[rng.integers(len(B),size=m)]; Y=o+g[:,None]*(A-o); lq=5*np.log(g)
            nl,nz=logp(Y,S,wide,extra); y=np.log(rng.random(m))<nl+lq-l[a]; X[a]=np.where(y[:,None],Y,A); l[a]=np.where(y,nl,l[a]); z[a]=np.where(y,nz,z[a])
        if s<steps//2 and s%20==19:
            g=np.argsort(-l)[:nw//4]; bad=np.where(l<l.max()-20)[0]
            if len(bad): X[bad]=X[rng.choice(g,len(bad))]+.3*(X[rng.choice(g,len(bad))]-X[rng.choice(g,len(bad))]); l[bad],z[bad]=logp(X[bad],S,wide,extra)
        if s>=steps//2 and s%4==0: ch.append(X.copy())
    i=l.argmax(); return X[i],float(z[i]),np.concatenate(ch),(l,z)
def show(P): return ' '.join('%s %s'%(k,np.percentile(v,[2.5,50,97.5]).round(3).tolist()) for k,v in orb.els(P[::max(1,len(P)//400)]).items())
def shifts(S,p,rad=30,n=300,seed=3,loc=0.):
    """S/N at n rigidly shifted places (at least 6 arcsec away), each the best within loc arcsec (0.5 steps)."""
    EN=S.en(p[None]); G=[(x*.5,y*.5) for x in range(-6,7) for y in range(-6,7) if np.hypot(x*.5,y*.5)<=loc+1e-9]; g=lambda o:max(S.sn(None,(o[0]+a,o[1]+b),EN)[0][0] for a,b in G); rng=np.random.default_rng(seed); c=[]
    while len(c)<n:
        o=rng.uniform(-rad,rad,2)
        if 6<np.hypot(*o)<rad: c.append(g(o))
    return g((0,0)),np.array(c)
def season(S,p,edges):
    a,b=S.ab(*S.en(p[None])); a,b=a[0],b[0]; r=[]
    for x,y in zip(edges[:-1],edges[1:]):
        m=(S.day>=x)&(S.day<y)
        if m.any(): r.append((x,y,int(m.sum()),round(float(a[m].sum()/np.sqrt(max(b[m].sum(),1e-9))),1),round(float(25-2.5*np.log10(max(a[m].sum()/max(b[m].sum(),1e-9),1e-5))),2)))
    return r
