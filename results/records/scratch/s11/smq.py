from env import *
from search import followup as f
import requests,csv,io
h,S=pickle.load(open(SC/'orbit.pkl','rb')); C=f.Cloud(S,1500,-100,115); mj0=C.T0-2400000.5; out={}
for d in range(-95,115,2):
    if (abs(d)>60) or (abs(d)>40 and d%6): continue
    ra,de,L,W=C.middle(mj0+d)
    for _ in range(4):
        try: r=requests.get('https://api.skymapper.nci.org.au/public/siap/dr4/query',params=dict(POS=f'{ra:.4f},{de:.4f}',SIZE='0.02',FORMAT='ALL',INTERSECT='covers',RESPONSEFORMAT='CSV'),timeout=90); break
        except requests.RequestException: r=None
    if r is None or not r.ok: print('no answer',d); continue
    for x in csv.DictReader(io.StringIO(r.text)):
        m=float(x['mjd_obs'])
        if abs(m-mj0-d)<=(1.01 if abs(d)<=40 else 3.01): out[x['unique_image_id']]=dict(x)
R=[]
for k,x in out.items():
    m=float(x['mjd_obs']); ra,de,L,W=C.middle(m); R.append((m,x['band'],x['exptime'],k,x['image_type'],round(m-mj0,1),round(ra,4),round(de,4),round(L*60),round(W*60)))
for r in sorted(R): print(*r)
json.dump(out,open(SC/'sm.json','w'))
