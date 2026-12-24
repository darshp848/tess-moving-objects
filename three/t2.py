"""Self-test: all three sectors are the first one. A peak must find itself; shifted places must find noise."""
import json, time, numpy as np
from three import joint3 as J, run
J.CAP=7.
S=[J.Sector((19,1,4)) for _ in range(3)]; run.W['S']=S
R=json.load(open('data/s0019_1_4/summary.json'))['fwd']
for x,y in ((72,1900),(386,1734),(337,745)):
    h=min(R,key=lambda h:np.hypot(h['x']-x,h['y']-y)); t=time.time(); q=run.one((h,[None],6.)); print(h['x'],h['y'],h['z'],'pairs',q['pairs'],'cells',q['reach'],round(q['seconds'],1),'s'); 
    for v in q['res'][:3]: print({k:v[k] for k in ('zj','pre','z','chi','par','bound','forward','places','segchi')})
