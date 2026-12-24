import sys,json,time,numpy as np,requests; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive'); import eph
from astropy.time import Time
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
S=requests.Session(); S.headers['User-Agent']='generic-client/1.0'; keep=[]; fail=0
for y in range(2001,2027):
    for m in (1,4,7,10):
        a=Time(f'{y}-{m:02d}-01'); b=Time(a.jd+91,format='jd'); ra,de=eph.sky(f,np.linspace(a.jd,b.jd,10)); r0,d0=np.median(ra),np.median(de); 
        u=f"https://archive.gemini.edu/jsonsummary/canonical/NotFail/imaging/{a.iso[:10].replace('-','')}-{b.iso[:10].replace('-','')}/ra={r0:.4f}/dec={d0:.4f}/sr=1.6d"
        for k in range(3):
            try:
                r=S.get(u,timeout=(15,60)); 
                if r.status_code==200: break
                print(y,m,r.status_code,r.text[:100])
            except Exception as e: print(type(e).__name__)
            time.sleep(3)
        else: fail+=1; continue
        for x in r.json():
            if x.get('ra') is None or not x.get('ut_datetime'): continue
            t=Time(x['ut_datetime']).jd; p,q_=eph.sky(f,[t]); s=np.hypot((x['ra']-p[0,0])*np.cos(np.radians(q_[0,0])),x['dec']-q_[0,0])
            if s<.12: keep.append(dict(sep=float(s),**{k:x.get(k) for k in ('filename','ut_datetime','instrument','filter_name','exposure_time','object','ra','dec','release')}))
print('failed',fail,'hits',len(keep)); json.dump(keep,open('gem.json','w'))
for k in sorted(keep,key=lambda k:k['sep'])[:40]: print(k)
