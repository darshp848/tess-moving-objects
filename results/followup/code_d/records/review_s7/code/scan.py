"""Scan my ephemeris for DECam CCDs in the Legacy viewer layers taken within 1.6 days of the sample date."""
import sys,re,time,json,requests,numpy as np; sys.path.insert(0,'/home/user/data/fu/review_s7/code'); from fetch import get
from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
W='/home/user/data/fu/review_s7/'; E=np.load(W+'eph_geo.npy'); J=[]
for m,ra,de,_ in E[(E[:,0]>=56200)&(E[:,0]<=60750)][::3]:
    doy=Time(m,format='mjd').datetime.timetuple().tm_yday; d=min(abs(doy-25),abs(doy-25-365),abs(doy-25+365))
    if d<=115: J+=[(m,ra,de,'ls-dr11'),(m,ra,de,'ls-dr10')]
print('queries',len(J),flush=True)
def one(a):
    m,ra,de,lay=a
    t=None
    for k in range(2):
        try:
            r=requests.get('https://www.legacysurvey.org/viewer/exposures/',params=dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer=lay),headers={'User-Agent':'python-requests'},timeout=(10,25))
            if r.status_code==200: t=r.text; break
        except Exception as e: pass
        time.sleep(1)
    if t is None: print('no answer',a,flush=True); return a,None
    L=[]
    for row in t.split('<tr>')[1:]:
        x=re.search(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml'%lay,row); y=re.search(r'decam (\w+) \d+',row); z=re.search(r'([\d.]+) sec',row); u=re.search(r'(c4d_\d{6}_\d{6})',row); v=re.search(r'MJD ([\d.]+)',row)
        if x and y and z and u and v: L.append((x.group(1),y.group(1),z.group(1),u.group(1),v.group(1)))
    return a,[q for q in L if abs(float(q[4])-m)<1.6]
out={}; fail=0
with ThreadPoolExecutor(3) as p:
    for i,(a,L) in enumerate(p.map(one,J)):
        if L is None: fail+=1; continue
        for q in L: out[(a[3],q[0])]=dict(lay=a[3],ccd=q[0],band=q[1],expt=float(q[2]),c4d=q[3],mjd=float(q[4]))
        if i%100==0: print(time.strftime('%H:%M:%S'),i,'found',len(out),'failed',fail,flush=True); json.dump(list(out.values()),open(W+'scan.json','w'))
json.dump(list(out.values()),open(W+'scan.json','w')); print('done',len(out),'failed queries',fail,sorted(set((v['c4d'],v['band'],v['lay']) for v in out.values())),flush=True)
