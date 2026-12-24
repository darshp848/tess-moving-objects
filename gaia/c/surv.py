"""do the known detections survive session A's reducer? single entry within 0.4 arcsec, no star within 0.5 arcsec"""
import sys;sys.path[:0]=['code','ga/gaia']
from ana2 import *
import tiles as T
d=load(sys.argv[1:]);q=d[d.seen&d.det&(d.kind!='comet')].copy();print(len(q))
A={k:np.load(f'ga/work/stars/{k}.npy',mmap_mode='r') for k in('start','stars','s_start','s_stars')}
# detection's own place
de=q.dec.values+q.dy.values/3600;ra=(q.ra.values+q.dx.values/3600/np.cos(np.radians(q.dec.values)))%360
s=np.empty(len(q),bool);T.match(ra,de,T.NX,T.OFF,A['s_start'],A['s_stars'],.4,s);t=np.empty(len(q),bool);T.match(ra,de,T.NX,T.OFF,A['start'],A['stars'],.5,t)
q['single']=s;q['star']=t;q['ok']=s&~t
print('single',s.mean(),'star',t.mean(),'survive',q.ok.mean())
q['den']=pd.cut(q.nbg,[-1,0,2,5,12,30,200]);print(q.groupby('den',observed=True)[['single','star','ok']].agg('mean').round(3).assign(n=q.groupby('den',observed=True).size()).to_string())
print(q.groupby(pd.cut(q.G,[10,18,19,19.5,20,20.5,21]),observed=True)[['single','star','ok']].mean().round(3).to_string())
print(q.groupby(pd.cut(q.rate,[0,1,2,5,10,40]),observed=True)[['single','star','ok']].mean().round(3).to_string())
q[['tid','single','star','ok']].to_csv('surv.csv',index=False)
