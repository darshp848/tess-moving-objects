import sys; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive')
import json,time,requests,numpy as np,eph; from collections import defaultdict
from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
S=requests.Session(); S.headers['User-Agent']='generic-client/1.0'
W=json.load(open('ps1_warps.json')); mj=np.array(sorted({float(w['mjd']) for w in W.values()})); ra,de=eph.sky(f,mj+2400000.5,'F51'); P=dict(zip(mj,zip(ra[0],de[0])))
C=defaultdict(set)
for w in W.values():
    m=float(w['mjd']); p=P[m]; a,b=float(w['ra']),float(w['dec'])
    if np.hypot((a-p[0])*np.cos(np.radians(b)),b-p[1])<.6: C[int(m)].add(m)
print(len(mj),'exposures; nights near',len(C))
def q(n):
    p=P[sorted(C[n])[0]]
    for k in range(5):
        try:
            r=S.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py',params=dict(ra=p[0],dec=p[1],type='warp',filters='grizy',sep='tab'),timeout=(15,90))
            if r.status_code==200: 
                L=r.text.strip().split('\n'); h=L[0].split('\t'); D=[dict(zip(h,l.split('\t'))) for l in L[1:]]; return n,p,[d for d in D if int(float(d['mjd']))==n]
        except Exception as e: print(type(e).__name__)
        time.sleep(3)
    print('FAILED',n); return n,p,[]
out=[]; 
with ThreadPoolExecutor(4) as ex:
    for n,p,D in ex.map(q,sorted(C)):
        for d in D: d['pra'],d['pde']=P.get(float(d['mjd']),p); out.append(d)
json.dump(out,open('ps1_hits.json','w'))
def M(jd,b):
    _,_,D,r=eph.sky(f,[jd],'F51',True); return dict(g=23.2,r=22.3,i=21.8,z=21.4,y=21.3)[b]-5*np.log10(42.05*41.4)+5*np.log10(D[0,0]*r[0,0])
S5=dict(g=22.0,r=21.8,i=21.5,z=20.9,y=19.7); g=defaultdict(dict)
for d in out: g[(int(float(d['mjd'])),d['filter'])].setdefault(d['mjd'],[]).append(d)
for k,v in sorted(g.items()):
    s=5*10**(.4*(S5[k[1]]-M(k[0]+2400000.5,k[1]))); print(Time(k[0],format='mjd').iso[:10],k[1],'exposures',len(v),'warps',sum(map(len,v.values())),'cells',{(x['projcell'],x['subcell']) for q in v.values() for x in q},'S/N single %.1f night %.1f'%(s,s*len(v)**.5),[str(round(float(m)%1,4))[1:] for m in v])
