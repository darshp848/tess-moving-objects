import sys,json,pickle,numpy as np,os; sys.path.insert(0,'/home/user/tess-moving-objects'); S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
from search import followup as f
from search.clib import L; L.omp_set_num_threads(1)
h,P=pickle.load(open(S+'j4b.pkl','rb')); R=json.load(open(S+'p4_ztf.json')); lo,hi,lab,nm=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3],int(sys.argv[4])
C=f.Cloud(P,6000,min(lo,-60)-30,max(hi,60)+30,seed=3,h=4.); r=f.ztf_stack(C,[q for q in R if lo<=q['day']<=hi],inject=tuple(map(float,sys.argv[5].split(','))),nmax=nm); r['dropped']=len(r.get('dropped',[])); print(lab,json.dumps(r),flush=True); json.dump(r,open(S+f'z4_{lab}.json','w'))
