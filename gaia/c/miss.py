import sys;sys.path.insert(0,'code')
from ana2 import *
d=load(sys.argv[1:]);q=d[d.seen&d.good&(d.kind!='comet')].copy()
q['Ghat']=q.V+q.sp.map((q[q.det].G-q[q.det].V).groupby(q[q.det].sp).median())
q=q[(q.Ghat<20.2)&(q.sp.map(q.det.groupby(q.sp).sum())>=4)]
top=np.where(q.fov==0,.2755,.4062);u=(top-q.ac)/.0990;q['row']=np.floor(u)+1;q['fr']=u-np.floor(u)
print(len(q),'obs',q.obs.mean(),'det',q.det.mean())
o=q[q.obs]
print(o.groupby('row').det.agg(['size','mean']).round(3).T.to_string())
i=o[(o.row>=1)&(o.row<=7)];print(i.groupby(pd.cut(i.fr,[0,.01,.02,.04,.1,.3,.7,.9,.95,.96,.97,.98,.99,1])).det.agg(['size','mean']).round(3).T.to_string())
c=i[(i.fr>.02)&(i.fr<.94)];print('clean',len(c),c.det.mean())
print(c.groupby('fov').det.mean().round(3).to_dict())
c=c.assign(den=c.nbg/291*3600*3600);print(c.groupby(pd.cut(c.nbg,[-1,0,1,3,8,20,100])).det.agg(['size','mean']).round(3).T.to_string())
print('nrow==0 among clean',(c.nrow==0).mean(),c[c.nrow==0].det.mean());c=c[c.nrow>0]
print('rate',c.groupby(pd.cut(c.rate,[0,2,5,8,12,30]),observed=True).det.agg(['size','mean']).round(3).T.to_string())
m=c[~c.det];print(len(c),len(m));print(m.assign(rev=m.ob/21600e9)[['full_name','rev','fov','ac','V','Ghat','err','sep','g','nrow','nfov','nbg','rate','r']].sort_values('rev').round(2).head(45).to_string())
