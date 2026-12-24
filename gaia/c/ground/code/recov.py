"""Per object and yearly opposition: position, V, and number of nights with >=3 positions from one survey station."""
import pandas as pd,numpy as np,os
from collections import defaultdict
from eph import *
SURV=set('G96 703 E12 F51 F52 T05 T08 M22 W68 R17 691 926 V00 D29 W84 X05 W94 W95 I41 G45 645 D00'.split())
SURV0=SURV-{'W84','X05'}
def jd80(s):
    y,m,d=int(s[:4]),int(s[5:7]),float(s[8:]); 
    a=(14-m)//12; yy=y+4800-a; mm=m+12*a-3
    return int(d)+(153*mm+2)//5+365*yy+yy//4-yy//100+yy//400-32045-.5+d%1
rows=[]
s=pd.read_csv('../sample.csv',dtype={'pdes':str},low_memory=False)
for _,r in s.iterrows():
    f=f"../obs/{r.pdes.replace(' ','_')}.txt"
    if not os.path.exists(f): continue
    c=defaultdict(int); 
    for l in open(f):
        l=l.rstrip('\n')
        if len(l)<80 or l[14] in 'svrxX': continue
        try: j=jd80(l[15:32].strip())
        except Exception: continue
        if j<2455000: continue
        c[(l[77:80],int(np.floor(j-.0)))]+=1   # JD day starts at noon UT; ok for Americas/Hawaii, may split W68/Q nights: minor
    nights=defaultdict(set)
    N=[(k[1],k[0]) for k,v in c.items() if v>=3 and k[0] in SURV]
    jd=np.arange(2455197.5,2461390,2.); 
    ra,dec,V,el,elo,rr,D=obs(helio(r.a,r.e,r.i,r.om,r.w,r.ma,r.epoch,jd),jd,r.H)
    pk=[k for k in range(45,len(jd)-1) if elo[k]==elo[max(0,k-60):k+61].max()]
    for k in pk:
        if jd[k]>2461330: continue
        w=[(j,q) for j,q in N if abs(j-jd[k])<=100]
        w0=[x for x in w if x[1] in SURV0]
        dn=sorted({j for j,_ in w})
        n2=any(dn[i+1]-dn[i]<=30 for i in range(len(dn)-1))
        y=2000+(jd[k]-2451544.5)/365.25
        rows.append(dict(obj=r.pdes,grp=r.grp,year=y,ra=ra[k],dec=dec[k],V=V[k],b=gal_b(ra[k],dec[k]),l=gal_l(ra[k],dec[k]),elat=el[k],r=rr[k],n=len(dn),n0=len({j for j,_ in w0}),ok2=n2,ok3=len(dn)>=3,st=' '.join(sorted({q for _,q in w}))))
d=pd.DataFrame(rows); d.to_csv('../recov.csv',index=False); print(len(d))
