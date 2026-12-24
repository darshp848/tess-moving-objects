import sys;sys.path.insert(0,'code')
from anchor import *
q,s=prep(sys.argv[1:]);c=q[(q.fr>.02)&(q.fr<.90)].copy()
c['y']=pd.cut(c.rev,[1000,1200,1400,1600,1800,2000,2300,2600,3000,3500,4000,4300,4600,5000,6000,7000,8000,9200])
for lo,hi in((16,19.7),(20,20.6),(20.6,21)):
    b=c[(c.Gp>lo)&(c.Gp<hi)];print(lo,hi);print(b.groupby('y',observed=True).agg(n=('det','size'),f=('det','mean')).join(b[b.fov==0].groupby('y',observed=True).det.mean().rename('f1')).join(b[b.fov==1].groupby('y',observed=True).det.mean().rename('f2')).round(2).T.to_string())
for a,b in((1000,2000),(2000,4000),(4000,9200)):
    for F in(0,1):
        z=c[(c.rev>=a)&(c.rev<b)&(c.fov==F)];print(a,b,F+1,len(z),np.round(fit(z),3))
