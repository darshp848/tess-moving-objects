import sys,pickle,time
sys.path[:0]=['tools/p']
import lite, desk, link_all as la
t=time.time()
from concurrent.futures import ThreadPoolExecutor
F=lite.collect(); print(len(F),'lists',time.time()-t,flush=True)
ks=sorted({(o['json']['sector'],o['json']['cam'],o['json']['ccd']) for o in F.values()})
with ThreadPoolExecutor(4) as p:
    for i,_ in enumerate(p.map(lambda k:lite.refhdr(*k),ks)):
        if i%20==0: print('hdr',i,time.time()-t,flush=True)
import numpy as np, requests as rq
from search import geom
_g=rq.get
def g2(*a,**k):
    for i in range(8):
        try:
            r=_g(*a,**k); r.raise_for_status(); return r
        except Exception as e:
            print('retry',repr(e)[:80],flush=True); time.sleep(2+2*i)
    raise
rq.get=g2
def pre(k): H=lite.refhdr(*k); geom.observer(np.array([H['t0']-.5,H['t1']+.5]))
seen={}
for k in ks: H=lite.refhdr(*k); seen.setdefault((round(H['t0'],1),round(H['t1'],1)),k)
with ThreadPoolExecutor(2) as p:
    for i,_ in enumerate(p.map(pre,seen.values())):
        if i%10==0: print('obs',i,len(seen),time.time()-t,flush=True)
L,P=la.load(); print(len(P),time.time()-t,flush=True)
secs={}
for f in L.values():
    a=f.pk['fwd']+f.pk['rev']
    if a: secs[f.meta['sector']]=(a[0]['line']['start'],a[0]['line']['stop'])
D=dict(P=[{k:v for k,v in q.items()} for q in P],secs=secs,cen={k:L[k].cen for k in L},noisy={k:L[k].noisy for k in L},src={k:(L[k].src,L[k].sha) for k in L})
pickle.dump(D,open(sys.argv[1],'wb')); print('done',time.time()-t)

