import sys,json,numpy as np;sys.path.insert(0,'.')
from search import stack
from search.known import load_known
F=stack.Field('data/s0023_1_2','fast');print('tref',F.tref,F.t[0],F.t[-1])
o=[q for q in load_known(23,1,2) if 'BQ311' in q['name']][0];tr=np.array(o['track']);print(o)
x,y=[np.interp(F.t,tr[:,0],tr[:,i],np.nan,np.nan) for i in (1,2)];x=np.nan_to_num(x,nan=-99);y=np.nan_to_num(y,nan=-99)
a,b,z=stack.score(F,x[None],y[None]);print('true track raw z',z,b.sum(),(a/np.sqrt(np.maximum(b,.1))).round(1)); k=np.argmin(abs(F.t-F.tref));print('at tref',x[k],y[k])
P={n:json.load(open(f'data/s0023_1_2/peaks_fast_{n}.json')) for n in('fwd','rev')}
t=P['fwd'];key=f'{int(x[k])//256*256}_{int(y[k])//256*256}';print(key,t[key]['sd'],[ (round(h['x']),round(h['y']),round(h['vx'],1),round(h['z'],1)) for h in t[key]['hits'][:8]],t[key]['npeak'],t[key]['dmin'])
R=json.load(open('results/part-gates/s0023_1_2.json'))
for n in('rev','fwd'):
  for h in R['peaks'][n]:
    if h['good'] and h['z']>7.5: print(n,round(h['z'],1),round(h['x']),round(h['y']),round(h['vx'],1),round(h['vy'],1),h['seg'],h['ends'])
