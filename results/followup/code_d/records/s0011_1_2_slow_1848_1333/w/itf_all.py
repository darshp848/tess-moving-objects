import sys,gzip,pickle; sys.path.insert(0,'/home/user/tess-moving-objects')
import numpy as np
from search import followup as f, known
h,S=pickle.load(open(sys.argv[1],'rb')); C=f.Cloud(S,300,-2900,2800); m0=C.T0-2400000.5; days=np.arange(-2880,2790,10.); G={}
for d in days: ra,de,L,W=C.middle(m0+d); G[d]=(ra,de,L)
import datetime; cache={}; n=0; hit=[]; D0=datetime.date(1858,11,17); dc={}
xs=np.array([known.sky2unit(*G[d][:2]) for d in days]); 
with gzip.open('/home/user/data/mpc/itf.txt.gz','rt',encoding='latin1') as fh:
    for l in fh:
        k=l[15:25]
        j=dc.get(k)
        if j is None:
            try: j=(datetime.date(int(k[:4]),int(k[5:7]),int(k[8:10]))-D0).days
            except ValueError: j=-1
            dc[k]=j
        d=j-m0
        if j<0 or not -2870<d<2780: continue
        try: h_=int(l[32:34]); de=int(l[45:47])
        except ValueError: continue
        q=int((d+2880)//10); r0,d0,L=G[days[q]]
        if abs(((h_*15+7.5-r0+180)%360)-180)>12 or abs((-de if l[44]=='-' else de)-d0)>4: continue
        try: t=j+float('0'+l[25:32].strip()); ra=15*(h_+int(l[35:37])/60+float(l[38:44])/3600); dd=de+int(l[48:50])/60+float(l[51:56])/3600; dd=-dd if l[44]=='-' else dd
        except ValueError: continue
        n+=1; key=round(t*8)/8
        if key not in cache: cache[key]=C.at(key)
        s=np.rad2deg(np.linalg.norm(cache[key]-known.sky2unit(ra,dd)[:,None],axis=0)).min()*3600
        if s<60: hit.append((round(float(s),1),l[5:12],k,round(t-m0,2),l[65:71].strip(),l[77:80]))
print('observations near the path',n,'within 60 arcsec:',sorted(hit)[:30])
