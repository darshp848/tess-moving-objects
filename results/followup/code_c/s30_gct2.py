"""Is there a second, equally good orbit nearer to the published numbers? Local maximisation started from the GCT0088 orbit and from random chain members."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from s30_gct import *
from s30_bary import el,MT,link as _l
rng=np.random.default_rng(8); C3=np.load(W+'ch3.npy'); C1=np.load(W+'ch1.npy'); cov=np.cov(C1.T)
o=minimize_scalar(lambda M:np.hypot(*((orb.sky(par(EL,M,2458800.5,'bary')[None],[orb.obs(MJ0,'geo')])[0][:,0]-tgt)*3600)),bounds=(.15,.19),method='bounded',options=dict(xatol=1e-10)); pg=par(EL,o.x,2458800.5,'bary')
def pr(n,X): b=el(orb.state(X),MT); print(n,'S/N %.2f'%S.sn(X[None])[0][0],'TESS chi2 %.2f'%tess_chi2(X[None])[0],'a %.4f e %.4f i %.3f node %.3f peri %.3f M %.3f'%b,flush=True)
pr('published, M free',pg); pr('best so far',best)
# start around the published orbit: vary all six by the short-arc covariance scaled down
for sc in (.3,1.):
    for sd in (1,2):
        P0=np.r_[pg+rng.multivariate_normal(np.zeros(6),cov*sc,6000)]; p,z,ch,_=sample(S,P0,300,96,seed=sd); pr(f'start at published, scale {sc} seed {sd}',p)
        if z>S.sn(np.load(W+'best3.npy')[None])[0][0]+.02: np.save(W+'best3b.npy',p); np.save(W+'ch3b.npy',ch); b=np.array([el(orb.state(x),MT) for x in ch[::30]]); print('   chain peri %.3f +- %.3f node %.4f +- %.4f a %.3f +- %.3f'%(b[:,4].mean(),b[:,4].std(),b[:,3].mean(),b[:,3].std(),b[:,0].mean(),b[:,0].std()))
