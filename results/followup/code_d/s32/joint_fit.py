import sys,json,pickle,os; sys.path.insert(0,'/home/user/fu')
import numpy as np
from search import orbit,joint,stack
D='/home/user/fu/data/'
def hit(d,x,y):
    return min((q for v in json.load(open(d+'/peaks_fast_fwd.json')).values() for q in v['hits']),key=lambda q:np.hypot(q['x']-x,q['y']-y))
F1=stack.Field(D+'s0032_1_2','fast');F2=stack.Field(D+'s0005_1_2','fast')
h1=hit(D+'s0032_1_2',814.7,1533.2)
r=[h for h in json.load(open('/tmp/s5.json'))['peaks']['fwd'] if abs(h['x']-758.9)<1][0]
h0,S1=pickle.load(open('/home/user/data/fu/s0032_1_2_fast_815_1533/orbit.pkl','rb'))
S1b=orbit.posterior(F1,h1,n=1000,steps=4000,walkers=256)      # a longer chain, so that enough orbits pass the second peak
print('long chain',len(S1b['chain']),flush=True)
import search.joint as J
S=J.posterior([F1,F2],[h1,r],S1b,n=1000,walkers=48,steps=1500)
os.makedirs('/home/user/data/fu/s32pair',exist_ok=True); S['V']=22.; pickle.dump((h1,S),open('/home/user/data/fu/s32pair/tmp.pkl','wb')); os.rename('/home/user/data/fu/s32pair/tmp.pkl','/home/user/data/fu/s32pair/orbit.pkl')
print(json.dumps(S['summary'])); json.dump(dict(summary=S['summary'],best_bary=np.asarray(S['best']['bary'][0]).tolist(),best_jd=float(S['best']['jd'][0])),open('/home/user/data/fu/s32pair/orbit.json','w'))
