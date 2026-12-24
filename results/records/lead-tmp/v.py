import sys,json;sys.path.insert(0,'.')
from search import vet,stack
from search.known import match,load_known
import numpy as np
d,mode,x,y,s=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]) if len(sys.argv)>5 else 1
F=stack.Field(d,mode)
P=json.load(open(f'{d}/peaks_{mode}_{"fwd" if s>0 else "rev"}.json'))
h=min((h for v in P.values() for h in v['hits'] if h['z']>6),key=lambda h:np.hypot(h['x']-x,h['y']-y)-h['z']*.3)
print(h); print(vet.picture(F,h,f'/tmp/v_{int(x)}_{int(y)}.png',s))
m=F.meta
if s>0:
  for q in match(m['sector'],m['cam'],m['ccd'],F.tref,h['x'],h['y'],h['vx'],h['vy'],tol_px=60,tol_v=6)[:8]: print({k:q[k] for k in ('name','V','r_au','vx','vy','sep_px','dv')})
