import sys,time; sys.path.insert(0,'.')
from search import stack
import json,os
for f in ('fwd','rev'):
  p=f'/tmp/peaks_fast_{f}.json'; os.path.exists(p) and os.remove(p)
stack.run('data/s0019_1_2','fast',only=[(1536,1280)],out='/tmp')
d=json.load(open('/tmp/peaks_fast_fwd.json'))['1536_1280']; print({k:v for k,v in d.items() if k!='hits'})
for h in d['hits'][:4]: print(h)
