import sys,json,time,numpy as np,requests; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive'); import eph
from astropy.time import Time
from concurrent.futures import ThreadPoolExecutor
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
S=requests.Session(); S.headers['User-Agent']='generic-client/1.0'
def get(p):
    for k in range(5):
        try:
            r=S.get('https://archive-api.lco.global/frames/',params=p,timeout=(15,120))
            if r.status_code==200: return r.json()
            print(r.status_code,r.text[:200])
        except Exception as e: print(type(e).__name__)
        time.sleep(4*(k+1))
def win(t):
    a,b=eph.sky(f,[t,t+5,t+10]); x1,x2,y1,y2=a.min()-.02,a.max()+.02,b.min()-.02,b.max()+.02
    p=dict(start=Time(t,format='jd').iso[:19],end=Time(t+10,format='jd').iso[:19],intersects=f'POLYGON(({x1:.4f} {y1:.4f},{x2:.4f} {y1:.4f},{x2:.4f} {y2:.4f},{x1:.4f} {y2:.4f},{x1:.4f} {y1:.4f}))',limit=100,include_related_frames='false')
    out=[]; p['offset']=0
    while True:
        r=get(p)
        if r is None: print('FAILED',p['start']); return None
        out+=r['results']
        if len(r['results'])<100: return out
        p['offset']+=100
ts=[t for t in np.arange(Time('2014-01-01').jd,Time('2026-12-24').jd,10)]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(win,ts))
al=[x for r in R if r for x in r]; print('windows',len(ts),'failed',sum(r is None for r in R),'frames',len(al)); json.dump(al,open('lco_all.json','w'))
from collections import Counter
print(Counter((x['observation_day'],x['site_id'],x['telescope_id'],x['instrument_id'],x['primary_optical_element'],x['exposure_time'],x['reduction_level'],x['target_name'],x['configuration_type'],x['public_date'][:10]) for x in al))
