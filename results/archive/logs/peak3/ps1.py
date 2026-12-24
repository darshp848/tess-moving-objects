import sys; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive')
import json,time,requests,numpy as np,eph; from collections import defaultdict
from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
S=requests.Session(); S.headers['User-Agent']='generic-client/1.0'
ts=np.arange(Time('2009-05-01').jd,Time('2015-06-30').jd,1.); ra,de=eph.sky(f,ts,'F51'); ra,de=ra[0],de[0]
# places every 0.12 deg along the path
pts=[]; 
for a,b in zip(ra,de):
    if not any(np.hypot((a-p[0])*np.cos(np.radians(b)),b-p[1])<.1 for p in pts): pts.append((a,b))
print(len(pts))
def q(p):
    for k in range(5):
        try:
            r=S.get('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py',params=dict(ra=p[0],dec=p[1],type='warp',filters='grizy',sep='tab'),timeout=(15,90))
            if r.status_code==200: return r.text
        except Exception as e: print(type(e).__name__)
        time.sleep(3)
    print('FAILED',p)
W={}
with ThreadPoolExecutor(4) as ex:
    for t in ex.map(q,pts):
        if not t: continue
        L=t.strip().split('\n'); h=L[0].split('\t')
        for l in L[1:]:
            d=dict(zip(h,l.split('\t'))); W[d['filename']]=d
print('warps',len(W)); json.dump(W,open('ps1_warps.json','w')); print(list(W.values())[0])
