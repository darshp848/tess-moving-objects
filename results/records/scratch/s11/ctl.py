from env import *
from search import followup as f
d=Path('/dev/shm/s11/az'); F=stack.Field(d,'fast'); h=json.load(open(SC/'hit_az.json')); json.dump({f"{h['tx']}_{h['ty']}":dict(mean=-.1038,sd=[.9165]*5,dmin=60.,hits=[h])},open(d/'peaks_fast_fwd.json','w'))
S=orbit.posterior(F,h,n=1500,walkers=96,steps=1200); pickle.dump((h,S),open(SC/'orbit_az.pkl','wb')); print({k:S['summary'][k] for k in ('r','a','e','i','zmax','n_eff')})
C=f.Cloud(S,1500,-100,115); mj0=C.T0-2400000.5
import archives as A
for m in (58529.32,58541.39,58555.39,58581.35,58610,58679.08,58709.01):
    j=A.jpl_radec('2013 AZ60',[m-1e-3,m]); ra,de=float(j[1,0]),float(j[1,1]); U=C.at(m); r0,d0,L,W=C.middle(m); E,N=f.offsets(U,r0,d0); e=((ra-r0+180)%360-180)*np.cos(np.radians(d0))*3600; n=(de-d0)*3600
    q=np.hypot(E-e,N-n); A2=np.cov(np.c_[E,N].T); z=np.array([e,n]); print(round(m-mj0),'truth minus middle',round(e),round(n),'arcsec; nearest orbit',round(q.min(),1),'region',round(L,2),round(W,2),'mahalanobis',round(float(np.sqrt(z@np.linalg.solve(A2,z))),2),flush=True)
