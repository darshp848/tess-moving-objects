"""Orbit G: both TESS tracks plus the centroids of the compact source (cenF.json). Leave-one-night-out test. Then the places for every DECam exposure of the lists (metadata only)."""
from fit2 import *; import dec,sys
R=[r for r in json.load(open(D+'out/cenF.json')) if 'ra' in r]
A=[(r['mjd'],'decam',float(r['ra']),float(r['dec']),float(np.hypot(r['err'],.1))) for r in R]
def fit(A):
    F=Joint(add=A); p,c,cov=solve(F); return F,p,c,cov
F,p,c,cov=fit(A); P=draws(F,p,cov); X=F.state(P); m=len(F.sg); r=F.res(p,raw=True)[0]; print('ALL chi2 %.1f for %d numbers'%(c,2*m-6),{k:(round(float(v[0]),4),round(float(v.std()),4)) for k,v in elements(X).items()}); print(' TESS residuals RA',r[:m-len(A)].round(1),'Dec',r[m:2*m-len(A)].round(1)); np.savez(D+'out/cloudG.npz',P=P,X=X,T0=T0)
for k,q in enumerate(R): print('  ',q['image'],q['band'],'S/N',q['sn'],'residual E %.2f N %.2f'%(r[m-len(A)+k],r[2*m-len(A)+k]),'err %.2f'%A[k][4])
nights={}
for k,q in enumerate(R): nights.setdefault(int(q['mjd']-.2),[]).append(k)
print('leave one night out:')
for n,ks in nights.items():
    B=[a for k,a in enumerate(A) if k not in ks]; F2,p2,c2,cov2=fit(B); X2=F2.state(draws(F2,p2,cov2,n=200))
    for k in ks: a,d=sky(X2,[A[k][0]],'decam'); cd=np.cos(np.radians(A[k][3])); print('  ',R[k]['image'],R[k]['band'],'measured minus predicted E %.2f N %.2f arcsec'%((A[k][2]-a[0,0])*cd*3600,(A[k][3]-d[0,0])*3600),'prediction sd %.2f %.2f'%(a[:,0].std()*cd*3600,d[:,0].std()*3600))
