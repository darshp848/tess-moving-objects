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
print('--- objects with good orbit, at least 5 detections and 15% of transits found')
h=d[d.seen&d.obs&d.good].groupby('sp').det.agg(['sum','mean']);h=h[(h['sum']>=5)&(h['mean']>.15)].index;q=q[q.sp.isin(h)&q.good&((q.G-q.groupby('sp').G.transform('median')).abs()<.8)]
print(len(q),len(h),q[['single','star','ok']].mean().round(3).to_dict())
print(q.groupby([pd.cut(q.G,[10,19,19.5,20,20.25,20.5,20.75,21])],observed=True)[['single','star','ok']].mean().round(3).assign(n=q.groupby([pd.cut(q.G,[10,19,19.5,20,20.25,20.5,20.75,21])],observed=True).size()).to_string())
print(q.groupby(pd.cut(q.nbg,[-1,0,2,5,12,200]),observed=True)[['single','star','ok']].mean().round(3).to_string())
m=q[~q.single].copy();m['rev']=m.ob/21600e9;print(m.groupby(pd.cut(m.rev,[1000,1500,2500,3500,4500,5500,6500,7500,8500,9200]),observed=True).size().div(q.groupby(pd.cut(q.ob/21600e9,[1000,1500,2500,3500,4500,5500,6500,7500,8500,9200]),observed=True).size()).round(3).to_string())
for r in(.6,1.,2.):
    s2=np.empty(len(q),bool);T.match((q.ra.values+q.dx.values/3600/np.cos(np.radians(q.dec.values)))%360,q.dec.values+q.dy.values/3600,T.NX,T.OFF,A['s_start'],A['s_stars'],r,s2);print('single within',r,s2.mean())
