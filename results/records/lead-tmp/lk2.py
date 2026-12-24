import sys,json,os;src=open('/tmp/lk.py').read().split("def tr(")[0];exec(src)
from search import load,geom
d='data/s0019_1_2g'
if not os.path.exists(d+'/meta.json'):
  os.makedirs(d,exist_ok=True);keys=load.frames(19,1,2);n=len(keys);mid=next(x for x in (load.grab(keys[j]) for j in range(n//3,n)) if x[1] is not None)
  m=json.load(open('data/s0019_1_1/meta.json'));m['ccd']=2;m['wcs']=mid[2].tostring(sep='\n');json.dump(m,open(d+'/meta.json','w'));open(d+'/t_fast.json','w').write(open('data/s0019_1_1/t_fast.json').read())
h=[h for h in json.load(open('results/part-gates/s0019_1_2.json'))['peaks']['fwd'] if abs(h['x']-848.3)<1][0]
a=convert(Small(d,'fast'),h)
F=Small('data/s0073_1_4','fast');hh=[h for h in json.load(open('results/part-epoch2/s0073_1_4.json'))['peaks']['fwd'] if h['good']]
for h2 in hh:
  try:r=link.fit([a,convert(F,h2)])
  except Exception as e: print('err',e);continue
  if r is None: continue
  v=link.verdict(r)
  if h2['z']>8 or v=='LINK': print(round(h2['z'],1),round(h2['x']),round(h2['y']),{k:round(float(r[k]),4) for k in('chi2','dof','prob','r','a','e','i','q')},v)
h2=[h for h in hh if h['z']>8.5][0];b=convert(F,h2);r=link.fit([a,b]);print({k:v for k,v in r.items() if k in('par','t0','cov')}.keys(), [k for k in dir(link) if not k.startswith('_')])
json.dump([a,b],open('/tmp/p2tracks.json','w'))
import inspect;print(inspect.signature(link.predict));print(inspect.getdoc(link.predict))
