"""Orbit from the two TESS tracks (prior = n1_orbit0 with its covariance) and ZTF stacks. fit.py OUT.json STEPS WIN.npz [WIN.npz ...] [pts=FILE.json]
Log likelihood = S/N^2 / 2 of the summed images minus chi2 / 2 of the TESS prior and of single measured places."""
from lib import *
out,steps=sys.argv[1],int(sys.argv[2]); wins=[a for a in sys.argv[3:] if not a.startswith('pts=')]; pf=[a[4:] for a in sys.argv[3:] if a.startswith('pts=')]
x0,c0,ep=load(R+'n1_orbit0.json'); L=np.linalg.cholesky(c0); W=[np.load(f) for f in wins]; pts=json.load(open(pf[0])) if pf else []
for w in W: assert len(w['t'])
D=[dict(psi=w['psi'],phi=w['phi'],t=w['t'],ra=w['ra'],de=w['de'],ob=observer(w['t'],'ztf')) for w in W]; Po=[(observer(p['mjd'],p['site']),p) for p in pts]
lo=min([ep]+[d['ob'][0].min() for d in D]+[float(o[0]) for o,_ in Po])-20; hi=max([ep]+[d['ob'][0].max() for d in D]+[float(o[0]) for o,_ in Po])+20
def lp(Z,full=False):
    X=x0+Z@L.T; O=orbit.Orbits(X,np.full(len(X),ep),lo,hi,h=8.); a=0; b=0; per=[]
    for d in D:
        E=np.empty((len(d['t']),len(X))); N=E.copy()
        for i,(j,o) in enumerate(zip(*d['ob'])): r,q=known.unit2sky(O.seen(j,o)[0]); E[i],N[i]=off(r,q,d['ra'][i],d['de'][i])
        u_,v=read(d['psi'],d['phi'],E,N); u_,v=u_.sum(0),v.sum(0); a=a+u_; b=b+v; per.append(u_/np.sqrt(np.maximum(v,1e-9)))
    z=a/np.sqrt(np.maximum(b,1e-9)) if D else np.zeros(len(X)); c=(Z**2).sum(1); cp=np.zeros(len(X)); res=[]
    for (j,o),p in Po: r,q=known.unit2sky(O.seen(float(j),o)[0]); e,n=off(p['ra'],p['dec'],r,q); cp+=(e**2+n**2)/p['err']**2; res.append((e,n))
    l=np.maximum(z,0)**2/2-(c+cp)/2; return (l,z,per,c,cp,res) if full else l
rng=np.random.default_rng(5); best=None; X=rng.normal(size=(6000,6))*1.3; X[0]=0; l=np.concatenate([lp(X[k:k+1500]) for k in range(0,6000,1500)]); k=np.argsort(-l)[:96]; X,l=X[k],l[k]; ch=[]; s_l=[]
for s in range(steps):
    for a,b in ((slice(0,48),slice(48,None)),(slice(48,None),slice(0,48))):
        A,B=X[a],X[b]; m=len(A)
        if s%3==2: j=np.argsort(rng.random((m,len(B))),1)[:,:2]; Y=A+rng.choice([1.,.7,.35],(m,1))*(B[j[:,0]]-B[j[:,1]])+rng.normal(size=(m,6))*1e-4; lq=0.
        else: g=(rng.random(m)+1)**2/2; o=B[rng.integers(len(B),size=m)]; Y=o+g[:,None]*(A-o); lq=5*np.log(g)
        nl=lp(Y); y=np.log(rng.random(m))<nl+lq-l[a]; X[a]=np.where(y[:,None],Y,A); l[a]=np.where(y,nl,l[a])
    if s<steps//2 and s%20==19:
        g=np.argsort(-l)[:24]; bad=np.where(l<l.max()-20)[0]
        if len(bad): X[bad]=X[rng.choice(g,len(bad))]+rng.normal(size=(len(bad),6))*.02; l[bad]=lp(X[bad])
    if s>=steps//2: ch.append(X.copy()); s_l.append(l.copy())
C=np.concatenate(ch); cl=np.concatenate(s_l); b=C[cl.argmax()]; _,z,per,c,cp,res=lp(np.vstack([b,b]),True); Xs=x0+C@L.T; h=known.sun_state(ep); f=lambda V:orbit.elements(V[:,:3]-h[0][0],V[:,3:]-h[1][0]); eb,es=f((x0+b@L.T)[None]),f(Xs[::7])
j=dict(what='TESS tracks + '+', '.join(os.path.basename(w) for w in wins)+(f' + {len(pts)} measured places' if pts else ''),epoch_jd_tdb=ep,bary_icrf_state_au_auday=(x0+b@L.T).tolist(),cov=np.cov(Xs.T).tolist(),sn_all=round(float(z[0]),2),sn_each={os.path.basename(w):round(float(p[0]),2) for w,p in zip(wins,per)},chi2_from_tess_best=round(float(c[0]),2),chi2_points=round(float(cp[0]),2),point_residuals_arcsec=[[round(float(e[0]),2),round(float(n[0]),2)] for e,n in res],elements_helio_j2000={k:[round(float(eb[k][0]),4),round(float(es[k].std()),4)] for k in eb})
json.dump(j,open(out,'w'),indent=1); print({k:v for k,v in j.items() if k!='cov'}); print('half chains, sd of a:',[round(float(f(x0+q@L.T)['a'].std()),4) for q in (C[:len(C)//2:7],C[len(C)//2::7])])
