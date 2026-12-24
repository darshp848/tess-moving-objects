import requests,json,os,time
from concurrent.futures import ThreadPoolExecutor
C={}
for a,b in (('2020-04-01','2020-05-20'),('2020-05-20','2020-07-05'),('2020-07-05','2020-09-15'),('2020-01-01','2020-04-01')):
    off=0
    while off<1500:
        try: r=requests.get('https://archive-api.lco.global/frames/',params=dict(instrument_id='fa12',primary_optical_element='ip',reduction_level=91,configuration_type='EXPOSE',start=a,end=b,limit=100,offset=off),timeout=90).json()
        except Exception as e: print(type(e).__name__); break
        for x in r['results']:
            t=x['target_name'] or ''
            if x['exposure_time']>=60 and '1852' not in t and not any(k in t.upper() for k in ('MOA','OGLE','BLG','KMT','AUTO')): C.setdefault((t,x['observation_day']),[]).append((x['basename'],x['exposure_time'],x['observation_date']))
        off+=100
        if not r.get('next'): break
print(len(C)); P=[]; S={}
for (t,d),v in sorted(C.items(),key=lambda q:abs(int(q[0][1].replace('-',''))-20200612)):
    if S.get(t,0)<2: P.append(max(v,key=lambda q:q[1])); S[t]=S.get(t,0)+1
P=P[:36]; print(P[:40]); json.dump(P,open('fringe_list.json','w')); os.makedirs('fr',exist_ok=True)
def g(p):
    fn='fr/'+p[0]+'.fits.fz'
    for k in range(3):
        if os.path.exists(fn): return 1
        try: u=requests.get('https://archive-api.lco.global/frames/',params=dict(basename_exact=p[0]),timeout=60).json()['results'][0]['url']; c=requests.get(u,timeout=(15,180)).content; open(fn,'wb').write(c); return 1
        except Exception as e: print(type(e).__name__); time.sleep(3)
    return 0
with ThreadPoolExecutor(4) as ex: print(sum(ex.map(g,P)))
