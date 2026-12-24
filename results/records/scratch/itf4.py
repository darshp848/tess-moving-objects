import sys,gzip,json,pickle,csv,numpy as np
S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'; sys.path.insert(0,S); import rf
from search import orbit,known; FR=pickle.load(open(S+'j4b.pkl','rb'))[1]['frame']
X_,l_,pp,pb=pickle.load(open(S+'zorb_99999.pkl','rb')); p=np.r_[pb,pp[:59]]; q=orbit.pack(FR,p,np.zeros(60)); lo,hi=2453000.5,2461400.5; O=orbit.Orbits(q['bary'],q['jd'],lo-10,hi+10,h=8.); T=np.arange(lo,hi,2.); g=lambda jd:known.eph()[0,3].compute(jd)/known.AU+known.eph()[3,399].compute(jd)/known.AU
U=np.array([O.seen(t,g(t))[0] for t in T]); m=U.mean(2); m/=np.linalg.norm(m,axis=1)[:,None]; sp=np.array([np.rad2deg(np.arccos(np.clip((U[i].T@m[i]),-1,1))).max()*3600 for i in range(len(T))]); print('spread arcsec 2004, 2010, 2015, 2020, 2026',[round(sp[int((known.key_btjd(f'tess{y}001000000-')+2457000-lo)/2)]) for y in (2004,2010,2015,2020,2026)])
from scipy.interpolate import CubicSpline
cs=CubicSpline(T,m); n=0; hit=[]; buf=[]; dj={}
def flush():
    global buf
    if not buf: return
    t=np.array([b[1] for b in buf]); u=known.sky2unit(np.array([b[2] for b in buf]),np.array([b[3] for b in buf])).T; c=cs(t); c/=np.linalg.norm(c,axis=1)[:,None]; s=np.rad2deg(np.linalg.norm(u-c,axis=1))*3600; lim=np.interp(t,T,sp)+15
    for i in np.where(s<np.maximum(lim,20))[0]: hit.append((round(float(s[i]),1),*buf[i]))
    buf=[]
with gzip.open(S+'mpc/itf.txt.gz','rt',encoding='latin1') as f:
    for l in f:
        k=l[15:25]
        try:
            if k not in dj: dj[k]=(np.datetime64(k.replace(' ','-'))-np.datetime64('2000-01-01')).astype(int)+2451544.5
            if not lo<dj[k]<hi: continue
            h_=int(l[32:34])
            if not 2<=h_<=6: continue
            ra=15*(h_+int(l[35:37])/60+float(l[38:44])/3600); de=int(l[45:47])+int(l[48:50])/60+float(l[51:56])/3600; de=-de if l[44]=='-' else de
            if not 30<de<45: continue
            buf.append((l[5:12],dj[k]+float('0'+l[25:32].strip()),ra,de,l[65:71],l[77:80],k)); n+=1
            if len(buf)>50000: flush()
        except ValueError: pass
flush(); print('ITF observations near the path in RA 2h-7h, Dec 30-45:',n,'within 20 arcsec or the spread:',len(hit)); [print(h) for h in sorted(hit)[:12]]
o=q['el']; med={k:np.median(v) for k,v in o.items()}; print(med)
import re
def near(a,e,i,O,w): return abs(a-med['a'])<3 and abs(i-med['i'])<.7 and abs((O-med['node']+180)%360-180)<2.5
k=0
with gzip.open(known.CACHE/'MPCORB.DAT.gz','rt',encoding='latin1') as f:
    for l in f:
        try: w,Om,i,e,a=[float(l[a:b]) for a,b in ((37,46),(48,57),(59,68),(70,79),(92,103))]
        except ValueError: continue
        if near(a,e,i,Om,w): print('MPCORB similar',l[:7],l[166:194].strip(),a,e,i,Om,w); k+=1
print('MPCORB similar orbits',k)
for r in json.load(open(S+'sd/supp.json')):
    if None not in (r['a'],r['e'],r['i'],r['node'],r['peri']) and near(r['a'],r['e'],r['i'],r['node'],r['peri']): print('reported similar',r)
