import sys,json,pickle,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import known
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
h,P=pickle.load(open(S+'j3.pkl','rb')); T0=2457000+P['t0']; R=json.load(open(S+'sd/supp.json')); ob=known.tess(23); o=ob(P['t0']); ov=ob(P['t0'],1); s,sv=[z[0] for z in known.sun_state(T0)]
u=P['bary'][:,:3].mean(0)-o; u/=np.linalg.norm(u); n=0; near=[]
A={k:np.array([float(r[k]) if r[k] is not None else np.nan for r in R]) for k in ('a','e','i','node','peri','M','epoch')}; a,e=A['a'],A['e']; full=np.isfinite(A['M'])&np.isfinite(A['epoch'])
def sky(M,j):
    p,v=known.kepler_state(a[j]*(1-e[j]),e[j],M,*np.deg2rad([A['i'][j],A['node'][j],A['peri'][j]])); D=p+s[:,None]-o[:,None]; d=np.linalg.norm(D,axis=0); U=D/d; w=v+sv[:,None]-ov[:,None]; mu=(w-(w*U).sum(0)*U)/d*206265/21; return np.rad2deg(np.arccos(np.clip(u@U,-1,1))),np.linalg.norm(mu,axis=0),d,mu
j=np.where(full)[0]; M=np.deg2rad(A['M'][j])+np.sqrt(known.GMS/a[j]**3)*(T0-A['epoch'][j]); sp,mu,d,_=sky(M,j)
V=P['bary'][:,3:].mean(0)
print('orbits',len(R),'with anomaly',len(j)); [print('  ',R[j[k]]['name'],R[j[k]]['mpc'],R[j[k]]['src'][:40],'sep',sp[k].round(2),'rate',mu[k].round(2),'d',d[k].round(1),'aei',a[j[k]],e[j[k]],A['i'][j[k]],'H',R[j[k]]['H']) for k in np.argsort(sp)[:8]]
print('no anomaly: any place on the orbit within 1 deg at 3-4 px/day (all 3117 orbits scanned)')
for k in range(len(R)):
    if not np.isfinite([a[k],e[k],A['i'][k],A['node'][k],A['peri'][k]]).all(): continue
    M=np.linspace(0,2*np.pi,4000); jj=np.full(4000,k); sp,mu,d,_=sky(M,jj); q=sp.argmin()
    if sp[q]<1 and 2.9<mu[q]<4: print('  ',R[k]['name'],R[k]['mpc'],R[k]['src'][:40],'min sep',sp[q].round(2),'rate',mu[q].round(2),'d',d[q].round(1),'aei',a[k],e[k],A['i'][k],'anomaly known' if full[k] else 'NO anomaly','M needed',np.rad2deg(M[q]).round(1),'H',R[k]['H'])
