import sys; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive')
import json,time,requests,numpy as np,eph,csv,io
from astropy.time import Time
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
S=requests.Session(); S.headers['User-Agent']='generic-client/1.0'
def tap(url,q,**k):
    try:
        r=S.post(url,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q,**k),timeout=(15,200)); 
        if r.status_code!=200: print(url,r.status_code,r.text[:300]); return []
        return list(csv.DictReader(io.StringIO(r.text)))
    except Exception as e: print(url,type(e).__name__); return []
# MAST CAOM by TAP: all missions, imaging, yearly boxes
n=0
for y in range(2000,2027):
    ts=np.arange(Time(f'{y}-01-01').jd,Time(f'{y}-12-31').jd,5); ra,de=eph.sky(f,ts); ra,de=ra[0],de[0]
    R=tap('https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync',f"select obs_collection,obs_id,instrument_name,filters,s_ra,s_dec,t_min,t_max,t_exptime,dataproduct_type,target_name,s_fov,dataRights from obscore where s_ra between {ra.min()-.3} and {ra.max()+.3} and s_dec between {de.min()-.3} and {de.max()+.3} and t_min between {ts[0]-2400000.5} and {ts[-1]-2400000.5} and obs_collection in ('HST','JWST','GALEX','SWIFT','SPITZER_SHA','HLA')") if y in (2000,) else None
    if R is None: break
    print(y,len(R),R[:2])
