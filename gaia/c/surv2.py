"""share of known detections kept by the star / single test, by galactic latitude, density and G"""
import sys;sys.path[:0]=['code','ga/gaia']
from anchor import *
import tiles as T
q,s=prep(sys.argv[1:]);q=q[q.det&((q.G-q.Gp).abs()<.8)].copy();A={k:np.load(f'ga/work/stars/{k}.npy',mmap_mode='r') for k in('start','stars','s_start','s_stars')}
de=q.dec.values+q.dy.values/3600;ra=(q.ra.values+q.dx.values/3600/np.cos(np.radians(q.dec.values)))%360
a=np.empty(len(q),bool);T.match(ra,de,T.NX,T.OFF,A['s_start'],A['s_stars'],.4,a);t=np.empty(len(q),bool);T.match(ra,de,T.NX,T.OFF,A['start'],A['stars'],.5,t)
q['single']=a;q['star']=t;q['ok']=a&~t
R,D=np.radians(ra),np.radians(de);g0,d0=np.radians(192.85948),np.radians(27.12825);q['b']=np.degrees(np.arcsin(np.sin(D)*np.sin(d0)+np.cos(D)*np.cos(d0)*np.cos(R-g0)))
l=np.degrees(np.radians(122.93192)-np.arctan2(np.cos(D)*np.sin(R-g0),np.sin(D)*np.cos(d0)-np.cos(D)*np.sin(d0)*np.cos(R-g0)));l=(l+180)%360-180
q['zone']=np.select([(abs(q.b)<10)&(abs(l)<60),(abs(q.b)<10),(abs(q.b)<20)],['b<10 centre','b<10 other','b 10-20'],'b>20');q['l']=l
def tab(k):g=q.groupby(k,observed=True);return g[['single','star','ok']].mean().round(3).assign(n=g.size()).to_string()
print(len(q));print(tab('zone'));print(tab(pd.cut(q.nbg,[-1,0,2,5,12,30,300])));Gb=pd.cut(q.G,[10,18,19,19.5,20,20.25,20.5,20.75,21]);print(tab(Gb))
print(q.pivot_table(index=Gb,columns='zone',values='ok',aggfunc=['mean','size'],observed=True).round(3).to_string())
print(tab(pd.cut(q.rev,[1000,1284,1454,2000,3000,3760,5000,7000,9200])))
q.to_pickle('surv2.pkl')
