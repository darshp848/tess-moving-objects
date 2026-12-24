import sys; sys.argv=[sys.argv[0],'all']+sys.argv[1:]
exec(open('/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/zfit.py').read().split("if __name__=='__main__':")[0])
hi=float(sys.argv[2]); steps=int(sys.argv[3]); d=jd-T0; use=d<hi; full=(psi,phi,ra0,de0,c,jd,ob,n)
def pick(m):
    global psi,phi,ra0,de0,c,jd,ob,n
    psi,phi,ra0,de0,c,jd,ob=[v[m] for v in full[:7]]; n=int(m.sum())
pick(use); print('images in the fit',n,'days %.0f to %.0f'%((jd-T0).min(),(jd-T0).max()),flush=True)
mu=np.median(ch,0); Lc=np.linalg.cholesky(np.cov(ch.T)); rng=np.random.default_rng(1)
def lp(X):
    E,N=pos(mu+X@Lc.T); a,b=val(E,N); z=a.sum(0)/np.sqrt(np.maximum(b.sum(0),1e-9)); return np.maximum(z,0)**2/2-.5*(X**2).sum(1)*.09,z     # TESS prior widened about 3 times
X=rng.normal(size=(6000,6))*1.6; l,z=[np.concatenate(v) for v in zip(*[lp(X[k:k+1500]) for k in range(0,6000,1500)])]; print('random start: best S/N',np.sort(z)[::-1][:5].round(2),flush=True); k=np.argsort(-l)[:96]; X,l,z=X[k],l[k],z[k]
for s in range(steps):
    for a,b in ((slice(0,48),slice(48,None)),(slice(48,None),slice(0,48))):
        A,B=X[a],X[b]; m=len(A)
        if s%3==2: j=np.argsort(rng.random((m,len(B))),1)[:,:2]; Nn=A+rng.choice([1.,.7,.35],(m,1))*(B[j[:,0]]-B[j[:,1]]); lq=0.
        else: g=(rng.random(m)+1)**2/2; o=B[rng.integers(len(B),size=m)]; Nn=o+g[:,None]*(A-o); lq=5*np.log(g)
        nl,nz=lp(Nn); y=np.log(rng.random(m))<nl+lq-l[a]; X[a]=np.where(y[:,None],Nn,A); l[a]=np.where(y,nl,l[a]); z[a]=np.where(y,nz,z[a])
    if s<steps//2 and s%20==19: g=np.argsort(-l)[:24]; bad=l<l.max()-25; X[bad]=X[rng.choice(g,bad.sum())]+rng.normal(size=(bad.sum(),6))*.02; l[bad],z[bad]=lp(X[bad]) if bad.any() else (l[bad],z[bad])
    if s%40==39: print('  step',s+1,'S/N max %.2f median %.2f'%(z.max(),np.median(z)),flush=True)
b=l.argmax(); p=mu+X@Lc.T; pb=p[b:b+1]; el=orbit.pack(fr,p,np.zeros(len(p)))['el']; print('elements',{k:'%.3f +- %.3f'%(np.median(v),v.std()) for k,v in el.items()},'pull from the TESS median in sigma',X[b].round(1))
E,N=pos(pb); a,bb=val(E,N); q=jd-T0
def seas(L): return {k:(round(float(a[m].sum()/np.sqrt(bb[m].sum())),1),int(m.sum()),round(float(25-2.5*np.log10(max(a[m].sum()/bb[m].sum(),1e-6))),2)) for k,(l_,u_) in L.items() if (m:=(q>=l_)&(q<u_)).any()}
print('S/N, images, r mag by season',seas(dict(A=(-600,-33),near=(-33,33),B=(33,560),C=(560,930),D=(930,1300),E=(1300,1900))),'total %.2f'%(a.sum()/np.sqrt(bb.sum())))
r_=[(x*3,y*3) for x in range(-14,15) for y in range(-14,15) if 8<np.hypot(x*3,y*3)<43]; sh=np.array([sn(E,N,o)[0] for o in r_]); print('same orbit moved rigidly, %d places: max %.2f, sd %.2f'%(len(sh),sh.max(),sh.std()))
pickle.dump((X,l,p,pb),open(S+f'zorb_{hi:.0f}.pkl','wb'))
if (d>=hi).any():
    pick(d>=hi); E,N=pos(np.r_[pb,p]); G=[(x*.5,y*.5) for x in range(-3,4) for y in range(-3,4) if np.hypot(x*.5,y*.5)<=1.5]; f_=lambda o:max(sn(E[:,:1],N[:,:1],(o[0]+x,o[1]+y))[0] for x,y in G); s0=f_((0,0)); print('PREDICTED images',n,'days %.0f to %.0f'%((jd-T0).min(),(jd-T0).max()),'spread of the predicted places arcsec',np.hypot(E.std(1),N.std(1)).max().round(2)); ct=[]
    while len(ct)<200:
        o=rng.uniform(-42,42,2)
        if 6<np.hypot(*o)<44: ct.append(f_(o))
    ct=np.array(ct); print('  S/N on the fitted orbit %.2f (exact place %.2f); 200 shifted: median %.2f max %.2f p %.4f'%(s0,sn(E[:,:1],N[:,:1])[0],np.median(ct),ct.max(),(1+(ct>=s0).sum())/201)); a,bb=val(E[:,:1],N[:,:1]); q=jd-T0; print('  by season',seas(dict(C=(560,930),D=(930,1300),E=(1300,1900))))
