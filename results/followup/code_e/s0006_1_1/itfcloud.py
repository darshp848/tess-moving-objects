import numpy as np, cloud as c
from search import known
S,h=c.load('m1',n=3000); z=np.load('/root/work/kd/itf.npz'); mid=2457000+S['t0']; t=z['t']; g=(abs(t-mid)<75)&(z['dt']>.005)&(z['dt']<1)&(abs(z['ra']-84)<12)&(abs(z['dec']-4)<9); i=np.flatnonzero(g); print('tracklets',len(i)); D=np.arange(-78,79,3.); P=c.places(S,[mid+d for d in D]); R=np.array([p[0] for p in P]); E=np.array([p[1] for p in P]); n=0
for j in i:
    d=t[j]-mid; k=int((d+78)//3); s=(d-D[k])/3; r=R[k]*(1-s)+R[k+1]*s; e=E[k]*(1-s)+E[k+1]*s; cd=np.cos(np.radians(4)); X=np.array([(r-z['ra'][j])*cd,e-z['dec'][j]])*3600; V=np.cov(X)+100*np.eye(2); m=np.median(X,1); q=m@np.linalg.solve(V,m)
    if q>14: continue
    vx=(R[k+1]-R[k])*cd*1200; vy=(E[k+1]-E[k])*1200; near=np.argsort((X**2).sum(0))[:200]; dv=np.hypot(np.median(vx[near])-z['vx'][j],np.median(vy[near])-z['vy'][j]); lim=max(25,.6/z['dt'][j]*1.5); n+=1; print(z['key'][j],'day %.2f chi2 %.1f off %s mag %.1f n %d rate %.0f %.0f cloud %.0f %.0f dv %.0f lim %.0f'%(d,q,m.round(0),z['mag'][j],z['n'][j],z['vx'][j],z['vy'][j],np.median(vx[near]),np.median(vy[near]),dv,lim),'<== RATE' if dv<lim else '')
print('in the cloud',n)
