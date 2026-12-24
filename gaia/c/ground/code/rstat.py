import pandas as pd,numpy as np
d=pd.read_csv('../recov.csv'); d=d[d.year>=2012]; d['ab']=d.b.abs()
cen=(d.l<60)|(d.l>300)
def t(q,cols=('ok2','ok3')): 
    return f"{len(q):4d} {q.obj.nunique():3d} | "+' '.join(f"{q[c].mean():.2f}" if len(q) else ' -- ' for c in cols)+f" median nights {q.n.median() if len(q) else 0:.0f} zero {np.mean(q.n==0) if len(q) else 0:.2f}"
for g in ['TJN','CEN']:
  for lo,hi in [(18.3,19.3),(19.3,19.9),(19.9,20.7)]:
    a=d[(d.grp==g)&d.V.between(lo,hi)]; print('=====',g,lo,hi)
    n=a[a.dec>-30]
    for x,y in [(0,5),(5,10),(10,15),(15,25),(25,90)]:
        m=(n.ab>=x)&(n.ab<y); c=(n.l<60)|(n.l>300)
        print(f'  |b|{x}-{y}: centre {t(n[m&c])}   || anti {t(n[m&~c])}')
    s=a[(a.ab>15)]
    for x,y in [(-90,-40),(-40,-30),(-30,-20),(-20,0),(0,20),(20,90)]: 
        q=s[(s.dec>=x)&(s.dec<y)]; print(f'  dec {x}..{y} |b|>15 {t(q)}')
q=d[(d.grp=='TJN')&d.V.between(19.3,20.7)&(d.ab>20)&(d.dec>-20)]; print(q.groupby(q.year.astype(int))[['ok2','ok3','n']].mean().round(2))
q=d[(d.grp=='CEN')&d.V.between(19,20.7)&(d.ab>20)&(d.dec>-20)]; print('CEN by r'); print(q.groupby(pd.cut(q.r,[5,8,12,18,31]))[['ok2','ok3','n']].agg(['mean','size']).round(2))
