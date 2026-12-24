import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import joint,orbit; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; D='/home/user/tess-moving-objects/data/'
F1,F2=Field(S+'s0019_1_4','slow'),Field(D+'s0073_1_3','slow'); h1,P=pickle.load(open(S+'p4.pkl','rb')); J=json.load(open(D+'s0073_1_3/peaks_slow_fwd.json')); H=[q for v in J.values() for q in v['hits']]; h2=min(H,key=lambda q:np.hypot(q['x']-1917.7,q['y']-1536.9)); print(h2); print('z>8 in S73:',sorted([(round(q['z'],1),round(q['x']),round(q['y']),round(q['vx'],2),round(q['vy'],2)) for q in H if q['z']>7],reverse=True)[:12])
R=joint.posterior([F1,F2],[h1,h2],P,steps=1500); print(json.dumps(R['summary'])); pickle.dump((h1,R),open(S+'j4.pkl','wb')); json.dump(h2,open(S+'p4b.json','w'))
