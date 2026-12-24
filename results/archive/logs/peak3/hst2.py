import sys; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive')
import requests,numpy as np,eph,json,time
from astropy.time import Time; from astropy.io.votable import parse_single_table; import io
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
def tap(url,q):
    for k in range(3):
        try:
            r=requests.post(url,data=dict(REQUEST='doQuery',LANG='ADQL',QUERY=q,MAXREC=100000),headers={'User-Agent':'generic-client/1.0'},timeout=(15,240)); return parse_single_table(io.BytesIO(r.content)).to_table()
        except Exception as e: err=type(e).__name__; time.sleep(3)
    print('ERR',err,getattr(r,'status_code',0) if 'r' in dir() else '')
near=[]
for y in range(2000,2027):
    ts=np.arange(Time(f'{y}-01-01').jd,Time(f'{y}-12-31').jd,5); ra,de=eph.sky(f,ts); ra,de=ra[0],de[0]
    T=tap('https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync',f"select obs_collection,obs_id,instrument_name,s_ra,s_dec,t_min,t_exptime,dataproduct_type,target_name from ivoa.obscore where s_ra between {ra.min()-.3} and {ra.max()+.3} and s_dec between {de.min()-.3} and {de.max()+.3} and t_min between {ts[0]-2400000.5} and {ts[-1]-2400000.5} and dataproduct_type='image'")
    if T is None: print(y,'failed'); continue
    n=0
    for r in T:
        if r['obs_collection'] in ('TESS','PS1','K2'): continue
        a,b=eph.sky(f,[float(r['t_min'])+2400000.5]); s=np.hypot((r['s_ra']-a[0,0])*np.cos(np.radians(b[0,0])),r['s_dec']-b[0,0])*60
        if s<20: near.append((y,round(float(s),2),r['obs_collection'],r['obs_id'],r['instrument_name'],float(r['t_exptime']),r['target_name'])); n+=1
    print(y,len(T),n,flush=True)
for x in sorted(near,key=lambda x:x[1])[:60]: print(x)
