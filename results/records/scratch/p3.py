import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit,geom,known; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
F=Field(S+'s0023_1_2','slow'); h=json.load(open(S+'p3hit.json'))
print('hit path z',orbit.zscore(F,orbit.hit_path(F,h)[None],orbit.tile_norm(F,h)))
P=orbit.posterior(F,h,steps=4000,n=1000); print(json.dumps(P['summary'])); pickle.dump((h,P),open(S+'p3.pkl','wb'))
print({k:np.percentile(v,[2.5,16,50,84,97.5]).round(2).tolist() for k,v in P['el'].items()}, 'retrograde share',(P['el']['i']>90).mean())
print('i histogram',np.histogram(P['el']['i'],[0,20,40,60,90,120,150,180])[0]/len(P['z']))
