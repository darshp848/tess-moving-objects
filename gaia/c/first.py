import sys;sys.path.insert(0,'code')
from ana2 import *
d=load(sys.argv[1:]);d=d[d.seen];print(len(d),d.sp.nunique(),'obs frac',round(d.obs.mean(),3),'good',round(d.good.mean(),3),'npage0',(d.npage==0).mean())
q=d[d.obs&d.good];x=q[q.det]
print('sep pct 5 50 90 95 99',np.percentile(x.sep,[5,50,90,95,99]).round(3))
m=x.groupby('sp').agg(n=('sep','size'),V=('V','median'),G=('G','median'),sG=('G','std'),kind=('kind','first'),name=('full_name','first'));m['off']=m.G-m.V
for k,z in m[m.n>=8].groupby('kind'):print(k,'G-V',len(z),z.off.median().round(3),(1.48*(z.off-z.off.median()).abs().median()).round(3))
b=np.r_[14,17,18,19,19.5,20,20.25,20.5,20.75,21,21.25,21.5,21.75,22,23]
for kd,z in q.groupby('kind'):
    t=z.groupby(pd.cut(z.V,b),observed=True).agg(n=('det','size'),objs=('sp','nunique'),f=('det','mean'),chance=('pch','mean'));print(kd);print(t.round(3).to_string())
