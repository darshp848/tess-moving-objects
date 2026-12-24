"""hierarchical ML fit of the per-transit detection probability against true (calm) G.
p(G)=p0/(1+exp((G-G50)/w)); per object G = V + off, off~N(mu,sig); per transit scatter s (rotation, photometric noise)"""
import sys;sys.path.insert(0,'code')
from ana2 import *
from scipy.optimize import minimize
from scipy.stats import norm
def fit(q,pr=True):
    O=np.linspace(-1.6,1.6,65)
    grp=[(z.V.values,z.det.values,np.where(z.det,z.G.values,0)) for _,z in q.groupby('sp')]
    gh,gw=np.polynomial.hermite_e.hermegauss(7);gw=gw/gw.sum()
    J=np.concatenate([np.full(len(v),i) for i,(v,_,_) in enumerate(grp)]);V=np.concatenate([g[0] for g in grp]);D=np.concatenate([g[1] for g in grp]);G=np.concatenate([g[2] for g in grp]);n=len(grp)
    M=V[:,None]+O[None]
    def nll(t,full=False):
        g50,lw,lp,mu,ls,lsc=t;w=np.exp(lw);p0=1/(1+np.exp(-lp));sg=np.exp(ls);sc=np.exp(lsc)
        P=lambda x:p0/(1+np.exp(np.clip((x-g50)/w,-50,50)))
        # detected: density of observed G times p(G); missed: average of 1-p over scatter
        ld=np.where(D[:,None],norm.logpdf(G[:,None],M,sc)+np.log(P(G)+1e-12)[:,None],0)
        mis=~D;pm=sum(wt*P(M[mis]+sc*h) for h,wt in zip(gh,gw));ld[mis]=np.log(1-pm+1e-12)
        L=np.zeros((n,len(O)));np.add.at(L,J,ld);L+=norm.logpdf(O,mu,sg)[None]
        m=L.max(1);return -(m+np.log(np.exp(L-m[:,None]).sum(1))).sum()
    r=minimize(nll,[20.7,np.log(.12),3.,-.15,np.log(.25),np.log(.12)],method='Nelder-Mead',options=dict(maxiter=900,xatol=2e-3,fatol=.05))
    t=r.x;return dict(G50=t[0],w=np.exp(t[1]),p0=1/(1+np.exp(-t[2])),mu=t[3],sig=np.exp(t[4]),scat=np.exp(t[5]),nobj=n,ntr=len(V),nll=r.fun)
if __name__=='__main__':
    d=load(sys.argv[1:]);q=d[d.seen&d.obs&d.good&(d.kind!='comet')&(d.pch<.02)&(d.V<22)]
    print({k:round(float(v),4) for k,v in fit(q).items()})
