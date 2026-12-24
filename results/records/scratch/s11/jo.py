from env import *
from search import joint
D7=SC/'s0037_1_2'; F1,F2=stack.Field(D,'fast'),stack.Field(D7,'fast'); h1,S1=pickle.load(open(SC/'orbit.pkl','rb'))
f=D7/'peaks_fast_fwd.json'
if f.exists(): J=json.load(open(f)); h2=max((h for v in J.values() for h in v['hits']),key=lambda h:h['z'] if np.hypot(h['x']-375.5,h['y']-1525.5)<4 else 0); 
json.dump(h2,open(SC/'hit37.json','w'),default=float); print({k:h2[k] for k in ('x','y','vx','vy','delta','va','vb','z','seg')})
S=joint.posterior([F1,F2],[h1,h2],S1,walkers=44,steps=900); pickle.dump((h1,S),open(SC/'orbit_j.pkl','wb')); print(json.dumps(S['summary'])); b=S['best']; print({k:round(float(v[0]),4) for k,v in b['el'].items()},b['jd'])
