import sys;sys.path.insert(0,'code')
from anchor import *
q,s=prep(sys.argv[1:]);c=q[(q.fr>.02)&(q.fr<.90)].copy()
G=[16,19.5,20,20.4,20.8];N=[-1,0,2,5,12,30,200]
t=c.groupby([pd.cut(c.nbg,N),pd.cut(c.Gp,G)],observed=True).det.agg(['size','mean']).unstack();print(t.round(3).to_string())
c['y']=pd.cut(c.rev,[1000,2000,3000,4000,5000,6000,7000,8000,9200])
b=c[(c.Gp>20)&(c.Gp<20.6)];print(b.groupby(['y','fov'],observed=True).agg(n=('det','size'),f=('det','mean'),G=('Gp','mean')).unstack().round(3).to_string())
r=c[(c.Gp<19.5)];print(r.groupby(pd.cut(r.rate,[0,2,5,10,20,40]),observed=True).det.agg(['size','mean']).round(3).T.to_string())
v=c[(c.Gp<20)&c.det];d=v.groupby('sp');print('scatter G',(v.G-v.V-d.apply(lambda z:(z.G-z.V).median(),include_groups=False).reindex(v.sp).values).std())
print('sep per axis',1.48*v.dx.abs().median(),1.48*v.dy.abs().median())
