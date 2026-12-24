from meas import *; from run1 import LIST
FL={'g':.02,'r':.02,'z':.02,'i':.02}
def data(ns=None):
    d=json.load(open(S+'a11/run1.json')); ns=ns or [n for n,_ in LIST]; ns=[n for n in ns if n in d]; f=lambda k:np.array([d[n][k] for n in ns]); s=np.sqrt(f('cen')**2+f('tie')**2+.02**2); return ns,f('mjd_mid'),f('ra'),f('dec'),s[:,0],s[:,1]
o=json.load(open(S+'wt/archive-hunt/results/archive/a11_orbit_all.json')); x0=np.array(o['state']); t0=o['epoch']; T0=2458395.5
def reep(x,ta,tb): return orb.solve_ivp(orb.rhs,(ta,tb),x,method='DOP853',rtol=1e-12,atol=1e-14).y[:,-1]
def els(x,Cv,t=T0,n=2000):
    Z=np.random.default_rng(3).multivariate_normal(x,Cv,n); E=[orb.el(z,t) for z in Z]; e=orb.el(x,t); return {k:(e[k],float(np.std([q[k] for q in E]))) for k in e}
if __name__=='__main__':
    ns,m,ra,de,sE,sN=data(); jd,P=orb.site(m); xs=reep(x0,t0,T0); cd=np.cos(np.radians(de))
    p=orb.places(xs,jd,P,T0)[0]; print('against the Mt Lemmon + ZTF orbit, not fitted:'); [print(n,'%+.2f %+.2f'%((a-q[0])*c*3600,(b-q[1])*3600)) for n,a,b,q,c in zip(ns,ra,de,p,cd)]
    # Mt Lemmon + ZTF orbit as an additional weak constraint
    A=orb.reep if 0 else None; h=np.array([1e-4]*3+[1e-7]*3); J=np.array([(reep(x0+h*np.eye(6)[i],t0,T0)-reep(x0-h*np.eye(6)[i],t0,T0))/(2*h[i]) for i in range(6)]).T; Cp=J@np.array(o['cov'])@J.T; w,V=np.linalg.eigh(Cp*np.outer(1/np.sqrt(np.diag(Cp)),1/np.sqrt(np.diag(Cp)))); L=(V/np.sqrt(np.maximum(w,1e-12))).T/np.sqrt(np.diag(Cp)); pri=lambda z:L@(z-xs)
    x,Cv,r,c2=orb.fit(xs.copy(),T0,jd,P,ra,de,sE,sN); n=len(ns); print('GROUND ALONE chi2 %.2f for %d dof'%(c2,2*n-6),els(x,Cv)); q=orb.places(x,jd,P,T0)[0]; dE,dN=(ra-q[:,0])*cd*3600,(de-q[:,1])*3600; [print(k,'%+.3f %+.3f  (%+.1f %+.1f sig)'%(a,b,a/s,b/t)) for k,a,b,s,t in zip(ns,dE,dN,sE,sN)]; print('rms %.3f'%np.sqrt(np.mean(np.r_[dE,dN]**2)))
    y,Cy,ry,cy=orb.fit(xs.copy(),T0,jd,P,ra,de,sE,sN,prior=pri); print('WITH Mt Lemmon/ZTF orbit chi2 %.2f (12+6 numbers..), prior part %.2f'%(cy,(ry[2*n:]**2).sum()),els(y,Cy)); q=orb.places(y,jd,P,T0)[0]; print([('%+.3f %+.3f'%((a-u[0])*c*3600,(b-u[1])*3600)) for a,b,u,c in zip(ra,de,q,cd)])
    json.dump(dict(x=x.tolist(),C=Cv.tolist(),t0=T0,chi2=c2,resE=dE.tolist(),resN=dN.tolist(),names=ns,y=y.tolist(),Cy=Cy.tolist(),chi2y=cy),open(S+'a11/ofit.json','w'))
