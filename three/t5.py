"""Speed and noise test with shifted places only; Sector 59 stands in for the third sector as well."""
import json, time, numpy as np
from three import joint3 as J, run
F=[(19,1,4),(59,1,4),(59,1,4)]; S=[J.Sector(f) for f in F]; run.W['S']=S
P=run.peaks(''); print(len(P))
for h in P[4:8]:
    t=time.time(); q=run.one((h,[1,2,3],6.)); print(round(h['x']),round(h['y']),round(h['z'],2),'pairs',q['pairs'],'cells',q['reach'],round(q['seconds'],1),'s'); 
    for v in q['res'][:9]: print('  ',{k:(np.round(v[k],2).tolist() if not isinstance(v[k],list) or k!='places' else v[k]) for k in ('set','zj','pre','z','a','chi','par','bound','forward','segchi')})
