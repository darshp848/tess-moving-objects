import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import joint,orbit; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
F1,F2=Field(S+'s0023_1_2','slow'),Field(S+'s0050_1_2','slow'); h1,P=pickle.load(open(S+'p3.pkl','rb')); h2=json.load(open(S+'p3b.json'))
print('S50 hit path z',orbit.zscore(F2,orbit.hit_path(F2,h2)[None],orbit.tile_norm(F2,h2)))
J=joint.posterior([F1,F2],[h1,h2],P,steps=int(sys.argv[1])); print(json.dumps(J['summary'],indent=0)); pickle.dump((h1,J),open(S+'j3.pkl','wb'))
