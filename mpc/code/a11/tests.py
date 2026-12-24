"""Orbit tests: each night left out, and the 2014 place predicted without it."""
from ofit import *
ns,m,ra,de,sE,sN=data(); o6=json.load(open(S+'a11/ofit.json')); xs=np.array(o6['x']); cd=np.cos(np.radians(de)); jd,P=orb.site(m); ng=np.array([n[4:10] for n in ns]); out={}
h=np.array([1e-4]*3+[1e-7]*3); xz=reep(x0,t0,T0); J=np.array([(reep(x0+h*np.eye(6)[i],t0,T0)-reep(x0-h*np.eye(6)[i],t0,T0))/(2*h[i]) for i in range(6)]).T; Cp=J@np.array(o['cov'])@J.T; D=np.sqrt(np.diag(Cp)); w,V=np.linalg.eigh(Cp/np.outer(D,D)); L=(V/np.sqrt(np.maximum(w,1e-12))).T/D; pri=lambda z:L@(z-xz)
def tst(lab,g,prior):
    x,Cv,r,c2=orb.fit((xz if prior else xs).copy(),T0,jd[g],P[g],ra[g],de[g],sE[g],sN[g],prior=pri if prior else None); Z=np.random.default_rng(2).multivariate_normal(x,Cv,300); q=orb.places(np.vstack([x,Z]),jd[~g],P[~g],T0); B=[]
    for k,j in enumerate(np.where(~g)[0]):
        dE=(q[1:,k,0]-q[0,k,0])*cd[j]*3600; dN=(q[1:,k,1]-q[0,k,1])*3600; C=np.cov(dE,dN); d=np.array([(ra[j]-q[0,k,0])*cd[j]*3600,(de[j]-q[0,k,1])*3600]); Ct=C+np.diag([sE[j]**2,sN[j]**2]); chi=float(d@np.linalg.solve(Ct,d)); B.append((ns[j],d.round(3).tolist(),np.sqrt(np.diag(C)).round(3).tolist(),round(chi,2))); print(lab,ns[j],'found minus predicted E %+.3f N %+.3f'%tuple(d),'prediction error %.3f %.3f'%tuple(np.sqrt(np.diag(C))),'chi2(2) %.2f'%chi)
    e=els(x,Cv,n=500); print('   elements a %.3f+-%.3f e %.4f+-%.4f i %.4f+-%.4f q %.3f+-%.3f r %.3f+-%.3f'%tuple(v for k in('a','e','i','q','r') for v in e[k]),flush=True); out[lab]=dict(places=B,el={k:list(map(float,v)) for k,v in e.items()})
for n in ('140813','181002','181103','181104'):
    for p in (False,True): 
        try: tst(('with Mt Lemmon/ZTF ' if p else 'ground alone ')+'without '+n,ng!=n,p)
        except Exception as e: print(n,p,repr(e)[:150])
# elements in place of the state at the standard epoch: residual test if the 2014 place were 4 arcsec wrong
for dE in (-4,4):
    r2=ra.copy(); r2[0]+=dE/3600/cd[0]; x,Cv,r,c2=orb.fit(xs.copy(),T0,jd,P,r2,de,sE,sN); print('2014 place moved %+d arcsec east: chi2 %.2f a %.2f'%(dE,c2,orb.el(x,T0)['a'])); out['2014 moved %+d'%dE]=[c2,orb.el(x,T0)['a']]
json.dump(out,open(S+'a11/tests.json','w'),indent=1)
