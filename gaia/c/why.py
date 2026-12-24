import sys;sys.path.insert(0,'code')
from ana2 import *
import glob
g=pd.read_csv('recov_known.csv',index_col=0);d=load(['b1','b2']);d=d[d.sp.isin(g.index)&d.det&(d.r>5.3)].copy();d['day']=d.tt-2457900;d=d[(d.day>275)&(d.day<995)]
red=np.sort(np.concatenate([np.load(f)['tid'] for f in glob.glob('ga/work/red/rev?????.npz')]));i=np.searchsorted(red,d.tid.values).clip(0,len(red)-1);d['red']=red[i]==d.tid.values
pr=np.sort(np.concatenate([np.r_[z['a'],z['b']] for z in map(np.load,glob.glob('ga/work/ph0_v1/pairs/rev?????.npz'))]));i=np.searchsorted(pr,d.tid.values).clip(0,len(pr)-1);d['pair']=pr[i]==d.tid.values
def f(z):
    z=z.sort_values('day');r=z[z.red&(z.g>19.2)].day.values;p=z[z.pair].day.values
    def vis(t):return t[np.r_[True,np.diff(t)>.6]] if len(t) else t
    a=vis(p);gap=np.subtract.outer(a,a);return pd.Series(dict(nred=len(r),vred=len(vis(r)),pv=len(a),link60=bool(((gap>.5)&(gap<60)).any()),link190=bool(((gap>.5)&(gap<190)).any())))
h=g.join(d.groupby('sp').apply(f,include_groups=False));h=h[h.Gp<20.5].fillna(dict(pv=0,link60=False,link190=False));h[['link60','link190']]=h[['link60','link190']].astype(bool)
print(h.groupby(['kind','rec']).agg(n=('pv','size'),vred=('vred','median'),pv=('pv','median'),link60=('link60','mean'),link190=('link190','mean')).round(2).to_string())
m=h[~h.rec];print(pd.crosstab(m.link60,m.vred.clip(upper=8)))
print(h[(h.kind=='distant')&~h.rec][['name','Gp','det','nred','vred','pv','link60','link190']].to_string())
print('=====');rmin=d.groupby('sp').r.min();rmax=d.groupby('sp').r.max();h['rmin']=rmin;h['rmax']=rmax;rt=d.groupby('sp').rate.median();h['rate']=rt
import re
t=h[(h.kind=='trojan')&h.link60&(h.vred>=8)]
print(t.groupby(pd.cut(t.rmin,[5.2,5.32,5.4,5.5,5.6,5.8,6])).agg(n=('rec','size'),rec=('rec','mean'),any=('tv',lambda s:(s>0).mean())).round(2).to_string())
print(t.groupby(pd.cut(t.r,[5.2,5.5,5.55,5.6,5.65,5.7,5.8,6])).agg(n=('rec','size'),rec=('rec','mean'),any=('tv',lambda s:(s>0).mean())).round(2).to_string())
b=d.groupby('sp').nbg.mean();h['nbg']=b;t=h.loc[t.index];print(t.groupby(pd.cut(t.nbg,[-1,.2,.5,1,3,20])).rec.agg(['size','mean']).round(2).to_string())
print(t.groupby(pd.cut(t.pv,[0,2,3,4,5,6,8,12])).rec.agg(['size','mean']).round(2).to_string())
print('tv of missed',t[~t.rec].tv.value_counts().to_dict())
print(t[~t.rec].sort_values('Gp').head(12)[['name','Gp','r','rmin','rmax','det','vred','pv','tv','nbg','rate']].round(2).to_string())
t.to_pickle('why.pkl')
