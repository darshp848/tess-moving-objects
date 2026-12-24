import sys,json,numpy as np;sys.path.insert(0,'.')
from search import stack,report
d=sys.argv[1];F=stack.Field(d,'fast')
for n,s in(('fwd',1),('rev',-1)):
  P=json.load(open(f'{d}/peaks_fast_{n}.json'))
  for v in P.values():
    for h in v['hits']: h.setdefault('u',float(np.interp(np.hypot(h['vx'],h['vy']),np.linspace(5.6,18.4,5),v['sd'])))
  H=[h for h in report.localise(F,report.dedupe(F,P,s,6.0),s) if h['good']]
  z=np.array([h['z'] for h in H]);print(d,n,{t:int((z>=t).sum()) for t in(6.5,7,7.25,7.5,7.75,8)})
  r=[h['rough'] for h in H if 'rough' in h];print('rough pct',np.percentile(r,[5,50,90,99]))
  for h in sorted(H,key=lambda h:-h['z'])[:8]: print('  ',round(h['z'],1),round(h['z0loc'],1),h['rough'],round(h['x']),round(h['y']),round(h['vx'],1),round(h['vy'],1),h['seg'])
