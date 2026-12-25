"""Positions of unnumbered objects from station W84 on the P4 nights: nearest to P4, and which fall inside the images that hold P4 (time within 40 s of the middle or start, within 1.1 deg of the image center)."""
import json,os,gzip,numpy as np,core,ours
from obs80 import jdn
S=os.environ['S']; o=json.load(open(S+'/known/o.json'))['A36']; X=np.array(o['state'])
def pl(jd): jd=np.atleast_1d(jd); d=core.look(X,o['epoch'],core.utc2tdb(jd),core.ground(jd,'W84'),core.P,core.MASS); return d/np.linalg.norm(d,axis=1)[:,None]
E=[(0,'2015-08-29T01:41:24Z',30),(562820,'2016-08-11T05:42:22.6Z',175),(488158,'2015-10-29T00:52:06.846Z',143),(660462,'2017-07-21T05:41:44.166Z',72),(660463,'2017-07-21T05:43:24.995Z',148),(661964,'2017-07-25T06:49:08.396Z',52),(661967,'2017-07-25T06:57:24.465Z',168),(669945,'2017-08-21T04:19:07Z',109),(670328,'2017-08-22T04:01:32Z',46),(1321786,'2024-08-26T06:28:11.075Z',90)]
R=[]
for l in open(S+'/known/work/w84.txt',encoding='latin1'):
    if l[15:19] not in('2015','2016','2017','2024'): continue
    try: jd=jdn(int(l[15:19]),int(l[20:22]),int(float(l[23:32])))-.5+float(l[23:32])%1; ra=15*(float(l[32:34])+float(l[35:37])/60+float(l[38:44])/3600); de=(-1 if l[44]=='-' else 1)*(float(l[45:47])+float(l[48:50])/60+float(l[51:56])/3600)
    except ValueError: continue
    R.append((jd,ra,de,l[5:12],l[65:71].strip(),l[72:77]))
J=np.array([r[0] for r in R]); U=core.unit(np.array([r[1] for r in R]),np.array([r[2] for r in R])); out={}; O={}
for f in ('MPCORB.DAT.gz','DAILY.DAT'):
    for l in (gzip.open(core.DL/'mpc'/f,'rt',encoding='latin1') if f.endswith('gz') else open(core.DL/'mpc'/f,encoding='latin1')):
        if len(l)>160: O[l[:7]]=(l[166:194].strip(),l[92:103].strip())
for e,t,x in E:
    j=ours.iso(t); mid=j+x/2/86400; p=pl(mid)[0]; m=abs(J-mid)<.5; s=np.degrees(np.linalg.norm(U-p,axis=1)); k=np.flatnonzero(m); k=k[np.argsort(s[k])]; same=[i for i in np.flatnonzero((abs(J-mid)*86400<x/2+40)) if s[i]<2.2]
    rec=lambda i:dict(name=O.get(R[i][3],(R[i][3],'no orbit'))[0],a=O.get(R[i][3],('','?'))[1],sep_deg=round(float(s[i]),3),dt_s=round((J[i]-mid)*86400),mag=R[i][4],ref=R[i][5]); out[e]=dict(positions_within_12h=int(m.sum()),nearest=[rec(i) for i in k[:3]],in_time_of_this_exposure=[rec(i) for i in same]); print(e,json.dumps(out[e])[:1200])
json.dump(out,open(S+'/known/work/w84_new.json','w'),indent=1)
