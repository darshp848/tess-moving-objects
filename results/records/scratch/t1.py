import sys,json,pickle,os,time; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,known
from search.stack import Field
from search.clib import L
import numpy as np
L.omp_set_num_threads(1); os.nice(5)
F=Field('/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/s0019_1_1','fast')
which=sys.argv[1]; steps=int(sys.argv[2])
if which=='peak': h={'x':1840.0,'y':1506.6875,'vx':17.1914,'vy':0.03335,'delta':5.660439,'va':0.00741251,'vb':0.000702823,'z':10.44}
else:
    p=json.load(open(F.d/'peaks_fast_fwd.json')); c=[h for v in p.values() for h in v['hits'] if abs(h['x']-1029)<8 and abs(h['y']-1164)<8 and h['vx']>5]
    print(len(c)); h=max(c,key=lambda h:h['z'])
print(h)
M=orbit.Model(F,h['x'],h['y']); Q=orbit.hit_path(F,h)
print('hit path z',orbit.zscore(F,Q[None],orbit.tile_norm(F,h)), 'norm',orbit.tile_norm(F,h),len(F.t))
S=orbit.posterior(F,h,steps=steps); print(json.dumps(S['summary'],indent=0))
pickle.dump((h,S),open(os.path.dirname(__file__)+f'/{which}.pkl','wb'))
