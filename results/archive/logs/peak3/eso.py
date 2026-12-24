import sys,json,time,numpy as np,requests,csv,io; sys.path.insert(0,'/home/user/tess-moving-objects/tools/archive'); import eph
from astropy.time import Time
o=json.load(open(eph.ROOT+'/results/archive/peak3_orbit.json')); f=eph.integrate([o['state']],o['epoch'],2451000,2461500)
def tap(q):
    for k in range(4):
        try:
            r=requests.post('https://archive.eso.org/tap_obs/sync',data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC=200000,QUERY=q),headers={'User-Agent':'generic-client/1.0'},timeout=(15,300))
            if r.status_code==200 and not r.text.startswith('<'): return list(csv.DictReader(io.StringIO(r.text)))
            print(r.status_code,r.text[:500])
        except Exception as e: print(type(e).__name__)
        time.sleep(5)
keep=[]
for y in range(2000,2027):
    t0=Time(f'{y}-01-01').jd; ts=np.arange(t0,t0+366,5); ra,de=eph.sky(f,ts); ra,de=ra[0],de[0]
    r=tap(f"select dp_id,instrument,telescope,ra,dec,exp_start,exposure,filter_path,object,dp_cat,dp_tech,dp_type,prog_id,release_date from dbo.raw where exp_start between '{y}-01-01T00:00:00Z' and '{y}-12-31T23:59:59Z' and ra between {ra.min()-1.2} and {ra.max()+1.2} and dec between {de.min()-1.1} and {de.max()+1.1} and dp_cat in ('SCIENCE','ACQUISITION','CALIB')")
    if r is None: print(y,'FAILED'); continue
    n=0
    for x in r:
        j=Time(x['exp_start'].rstrip('Z')).jd+float(x['exposure'] or 0)/172800; a,b=eph.sky(f,[j]); dx=(float(x['ra'])-a[0,0])*np.cos(np.radians(b[0,0])); dy=float(x['dec'])-b[0,0]; x['sep']=float(np.hypot(dx,dy)); x['pra'],x['pde'],x['jd']=float(a[0,0]),float(b[0,0]),j
        if x['sep']<1.0: keep.append(x); n+=1
    print(y,len(r),n,flush=True)
json.dump(keep,open('eso.json','w'))
