import sys; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive')
import numpy as np,eph,json,csv,io,euc
from astropy.time import Time
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500); U='https://hst.esac.esa.int/tap-server/tap/sync'
s,t=euc.tap("select column_name from tap_schema.columns where table_name='ehst.observation'",U); print(s,t.replace('\n',' ')[:900])
s,t=euc.tap("select observation_id,ra,dec,start_time,instrument_name,exposure_duration,obs_type,filter,fov_size from ehst.archive where ra between 170 and 210 and dec between 16 and 34 and start_time_mjd>51500",U); print(s,len(t),t[:300])
R=list(csv.DictReader(io.StringIO(t))) if s==200 else []; n=[]
j=[]
for r in R:
    try: j.append(Time(r['start_time'].replace(' ','T')[:23]).jd)
    except Exception: j.append(np.nan)
j=np.array(j); ok=np.isfinite(j); print(len(R),ok.sum(),np.nanmin(j) if len(j) else 0,np.nanmax(j) if len(j) else 0)
if len(R):
    a,b=eph.sky(f,np.where(ok,j,2455000)); a,b=a[0],b[0]
    for i,r in enumerate(R):
        if ok[i]:
            q=np.hypot((float(r['ra'])-a[i])*np.cos(np.radians(b[i])),float(r['dec'])-b[i])*60
            if q<15: n.append((round(q,2),r))
    for x in sorted(n,key=lambda x:x[0])[:20]: print(x)
