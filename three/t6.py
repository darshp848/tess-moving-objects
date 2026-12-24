import time, numpy as np
from three import joint3 as J, run
F=[(19,1,4),(59,1,4),(59,1,4)]; S=[J.Sector(f) for f in F]; h=run.peaks('')[5]
t=time.time(); T=J.table(S,h); print('table',time.time()-t,flush=True); t=time.time(); ce=J.cells(T); n=np.diff(ce[0][0]); print('cells',time.time()-t,(n>0).sum(),n.sum(),h['x'],h['y'],h['z'],T['d'][T['ok']][[0,-1]],flush=True)
for zm in (8.1,):
    for _ in range(2): t=time.time(); c,p=J.scan(S,T,ce,(3,30),(-4,41),zmin=zm); print('scan',zm,time.time()-t,p,c[:3].round(2),flush=True)
for q in c[:2]: t=time.time(); v=J.refine(S,T,q,(3,30),(-4,41)); print('refine',time.time()-t,v['pre'],v['zj'],np.round(v['z'],2),flush=True)
