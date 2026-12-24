"""Clouds from the S3 track plus ground positions: random distance and radial speed, the other four numbers solved with noise added."""
import orb,numpy as np
from orb import link,D,T0,trk
def white(p,G,fr):
    # track residual (4 numbers, whitened as line fit) and ground residuals in arcsec/sigma
    a=D.white(D.pred(p)-D.Y)
    if not G: return a
    s=orb.sky(p[None],[g[5] for g in G])[:,:,0]; c=np.cos(np.radians([g[2] for g in G]))
    b=np.concatenate([[(s[i,0]-g[1])*c[i]*3600/g[3],(s[i,1]-g[2])*3600/g[3]] for i,g in enumerate(G)]); return np.r_[a,b]
def cloud(G,n=1500,seed=0,emax=1.,rlim=(5,100),ntry=60000,track=True,verbose=False):
    """G: list of (mjd mid, ra, dec, sigma arcsec, site). Returns states and chi2 at best fit for their distance."""
    G=[(*g,orb.obs(g[0],g[4])) for g in G]; rng=np.random.default_rng(seed); P=[];X2=[]; m0=None
    ln=np.log(np.array(rlim)); st=np.array([1e-6,1e-6,1e-8,1e-8]); k=0
    while len(P)<n and k<ntry:
        k+=1; g=1/np.exp(rng.uniform(*ln)); p=np.array([0,0,0,0,g,rng.uniform(-1,1)*np.sqrt(2*link.GM*g)*g])
        for it in range(4):
            r=white(p,G,0)
            if it<2 or it==2: J=np.stack([(white(p+np.r_[np.eye(4)[j]*st[j],0,0],G,0)-r)/st[j] for j in range(4)],1)
            if it<3: p[:4]-=np.linalg.lstsq(J,r,rcond=None)[0]
        c=r@r
        if m0 is None or c<m0: m0=c
        if rng.random()>np.exp(-(c-min(m0,c))/2): continue
        L=np.linalg.cholesky(np.linalg.inv(J.T@J)+0e-30*np.eye(4)); p=p.copy(); p[:4]+=L@rng.normal(size=4)
        try: e=link.elements(D,p)['e']
        except Exception: continue
        if e<emax: P.append(p); X2.append(c)
    X2=np.array(X2); P=np.array(P); w=np.exp(-(X2-X2.min())/2)
    if verbose: print('  tries',k,'kept',len(P),'best chi2 %.2f'%m0,'data',4+2*len(G))
    return P,X2
def show(P):
    e=orb.els(P); return ' '.join('%s %s'%(k,np.percentile(v,[2.5,16,50,84,97.5]).round(2).tolist()) for k,v in e.items())
