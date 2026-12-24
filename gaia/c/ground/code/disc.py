"""Where were Trojans / Centaurs first designated, compared with where the same orbits were in the same year?"""
import pandas as pd,numpy as np,re
from eph import *
d=pd.read_csv('/home/user/w/sb/sbdb.csv',low_memory=False)
for c in 'H e a q i om w ma epoch'.split(): d[c]=pd.to_numeric(d[c],errors='coerce')
d=d[(d.e<1)&d.H.notna()&d.ma.notna()]
def dj(n):
    m=re.findall(r'((?:19|20)\d\d) ([A-HJ-Y])[A-Z]\d*',n)
    if not m: return np.nan
    y,h=m[-1]; return 2451544.5+(int(y)-2000)*365.25+(('ABCDEFGHJKLMNOPQRSTUVWXY'.index(h))+.5)*15.2
d['jd']=d.full_name.map(dj); d['yr']=2000+(d.jd-2451544.5)/365.25
d['grp']=np.where(d['class']=='TJN','TJN',np.where((d.q>5.45)&(d.q<30),'CEN',''))
d=d[(d.grp!='')&(d.yr>=2005)]
P=lambda D,jd:obs(helio(D.a.values,D.e.values,D.i.values,D.om.values,D.w.values,D.ma.values,D.epoch.values,jd),jd,D.H.values)
ra,de,V,el,elo,r,_=P(d,d.jd.values)
d=d.assign(ra=ra,dec=de,V=V,elat=el,r=r,b=np.abs(gal_b(ra,de)),l=gal_l(ra,de)); d['cen']=(d.l<60)|(d.l>300)
d.to_csv('../disc.csv',index=False)
for g in ['TJN','CEN']:
    a=d[(d.grp==g)&d.V.between(19,20.7)&((d.r<30)&(d.r>4))]; print('==',g,len(a)); print(a.groupby(pd.cut(a.yr,[2005,2010,2014,2018,2022,2025,2027])).size().to_dict())
    # comparison: whole group's orbits, position at own opposition in the year of each discovery
    pop=d[(d.grp==g)&(d.H.between(12.2,14.2) if g=='TJN' else True)]
    tot={}
    acc=[]
    for y,n in a.groupby(a.yr.astype(int)).size().items():
        jj=2451544.5+(y-2000)*365.25+np.arange(0,365,15.)
        X=[P(pop,j) for j in jj]; E=np.array([x[4] for x in X]); k=E.argmax(0); pick=lambda q:np.array([x[q] for x in X])[k,np.arange(len(pop))]
        R,D,VV=pick(0),pick(1),pick(2); ok=(VV>18.8)&(VV<20.7)
        acc.append(pd.DataFrame(dict(ra=R[ok],dec=D[ok],w=n/ok.sum())))
    p=pd.concat(acc); p['b']=abs(gal_b(p.ra,p.dec)); L=gal_l(p.ra,p.dec); p['cen']=(L<60)|(L>300)
    for x,y in [(0,5),(5,10),(10,15),(15,20),(20,90)]:
        for c in (True,False):
            o=((a.b>=x)&(a.b<y)&(a.cen==c)).sum(); e=p.w[(p.b>=x)&(p.b<y)&(p.cen==c)].sum(); print(f"|b| {x}-{y} {'centre' if c else 'anti  '} found {o:4d} expected {e:6.1f} ratio {o/max(e,.01):.2f}")
    for x,y in [(-90,-40),(-40,-30),(-30,-20),(-20,0),(0,20),(20,40),(40,90)]:
        o=((a.dec>=x)&(a.dec<y)&(a.b>15)).sum(); e=p.w[(p.dec>=x)&(p.dec<y)&(p.b>15)].sum(); print(f"dec {x}..{y} |b|>15 found {o:4d} expected {e:6.1f} ratio {o/max(e,.01):.2f}")
c=d[(d.grp=='CEN')&d.V.between(18.5,20.7)&(d.r<30)&(d.yr>=2016)]
print(c[['full_name','yr','V','r','ra','dec','b','cen','i']].sort_values('yr').round(2).to_string())
