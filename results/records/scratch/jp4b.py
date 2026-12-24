import sys,pickle,json,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import joint,orbit; from search.stack import Field; from search.clib import L
L.omp_set_num_threads(1); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; D='/home/user/tess-moving-objects/data/'
F1,F2,F3=Field(S+'s0019_1_4','slow'),Field(D+'s0073_1_3','slow'),Field(D+'s0059_1_4','slow'); h1,P=pickle.load(open(S+'j4.pkl','rb')); h2=json.load(open(S+'p4b.json')); h3=dict(x=1202.7,y=1565.3,tx=1024,ty=1536,delta=35.,va=.0037,vb=0.)
R=joint.posterior([F1,F2,F3],[h1,h2,h3],P,steps=1000); print(json.dumps(R['summary'])); pickle.dump((h1,R),open(S+'j4b.pkl','wb'))
