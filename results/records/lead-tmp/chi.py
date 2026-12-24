import sys,json,numpy as np;sys.path.insert(0,'.')
from search import cuts,inject
def chi2(h,k):
  s=np.array(h['seg']);w=np.array(h['segd']);W=w.sum();e=h['z']*np.sqrt(w/W);a=w>.5
  return ((s-e)**2/(1+(k*e)**2))[a].sum(), max(a.sum()-1,1)
def ok(h,k):
  q=cuts.stats(h)
  base=q['nseg']>=4 and q['rest']>=.65*h['z'] and q['npos']>=q['nseg']-1
  if k is None: return cuts.good(h)
  c,d=chi2(h,k); return base and c<=3.5*d+4
I=json.load(open('data/s0023_1_2/inj_slow.json'));P=json.load(open('data/s0023_1_2/peaks_slow_inj_fwd.json'))
V=np.array([o['V'] for o in I])
for k in (None,.2,.3,.4,.5,.7):
  z=inject.match(I,P,'slow',7.5,need=lambda h,v:ok(h,k)); r=[round(float((z[(V>=a)&(V<a+.5)]>0).mean()),2) for a in np.arange(20.5,22.5,.5)]
  n={}
  for d in ('s0023_1_2','s0019_1_1','s0019_1_4','s0050_1_2'):
    try:n[d]=[sum(ok(h,k) and h['z']>=7.5 for v in json.load(open(f'data/{d}/peaks_slow_{q}.json')).values() for h in v['hits']) for q in('fwd','rev')]
    except Exception as e:n[d]=None
  print(k,r,n)
