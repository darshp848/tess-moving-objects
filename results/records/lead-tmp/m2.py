import sys,json,numpy as np;sys.path.insert(0,'.')
from search import stack,cuts
from search.known import load_known
d,s,c,k,name=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5]
F=stack.Field(d,'slow');P=json.load(open(d+'/peaks_slow_fwd.json'))
o=[q for q in load_known(s,c,k) if name in q['name']][0];tr=np.array(o['track']);x,y=[np.interp(F.t,tr[:,0],tr[:,i]) for i in (1,2)]
a,b,z=stack.score(F,x[None],y[None]);print('true',z,(a/np.sqrt(b)).round(1),b.round(1))
K=np.argmin(abs(F.t-F.tref));print('at tref',x[K],y[K])
key=f'{int(x[K])//256*256}_{int(y[K])//256*256}';t=P[key];print(key,t['sd'],t['dmin'],t['npeak'])
for h in sorted(t['hits'],key=lambda h:np.hypot(h['x']-x[K],h['y']-y[K]))[:4]: print(round(h['x'],1),round(h['y'],1),round(h['vx'],2),round(h['vy'],2),round(h['z'],1),round(h['delta'],1),h['seg'],h['segd'],cuts.stats(h),cuts.good(h))
c=np.load(d+'/cube.npy',mmap_mode='r');X,Y=int(x[K]),int(y[K]);print('ref patch',np.load(d+'/ref.npy',mmap_mode='r')[Y-4:Y+5,X-6:X+7].astype(int))
