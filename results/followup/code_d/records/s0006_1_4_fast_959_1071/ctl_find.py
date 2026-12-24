# known distant objects near the field at mid-sector (two-body from MPCORB; only to choose a control)
import sys,gzip,numpy as np; sys.path.insert(0,'/home/user/fu')
from search import known
T0=2458479.16; s=known.sun_state(T0)[0][0]; o=known.eph()[0,3].compute(T0)/known.AU
o=o[:3]; D='0123456789ABCDEFGHIJKLMNOPQRSTUV'; rows=[]
import os
f=known.cached('MPCORB.DAT.gz','https://www.minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz'); print(f)
with gzip.open(f,'rt',encoding='latin1') as fh:
    for l in fh:
        if l.startswith('-----'): break
    for l in fh:
        try: M,w,O,i,e,a=[float(l[p:q]) for p,q in ((26,35),(37,46),(48,57),(59,68),(70,79),(92,103))]; H=float(l[8:13])
        except ValueError: continue
        if a*(1+e)<7 or a*(1-e)>45: continue
        y={'I':18,'J':19,'K':20}[l[20]]; jd=(np.datetime64(f'{y}{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}')-np.datetime64('2000-01-01')).astype(int)+2451544.5
        rows.append((l[166:194].strip(),l[105],a,e,i,O,w,M,jd,H))
a,e,i,O,w,M,jd,H=np.array([r[2:] for r in rows],float).T; R=np.deg2rad
p,v=known.kepler_state(a*(1-e),e,R(M)+np.sqrt(known.GMS/a**3)*(T0-jd),R(i),R(O),R(w))
d=p+s[:,None]-o[:,None]; dl=np.linalg.norm(d,axis=0); r=np.linalg.norm(p,axis=0); U=d/dl; V=H+5*np.log10(r*dl); ra,de=known.unit2sky(U); c=known.sky2unit(86.8438,11.4576); sep=np.rad2deg(np.arccos(np.clip(c@U,-1,1)))
k=np.where((sep<30)&(V<22.6)&(r<32)&(r>7))[0]
for j in k[np.argsort(sep[k])]: print(rows[j][0],rows[j][1],f'sep {sep[j]:.1f} V {V[j]:.1f} r {r[j]:.1f} a {a[j]:.1f} e {e[j]:.2f} i {i[j]:.0f} ra {ra[j]:.2f} de {de[j]:.2f}')
