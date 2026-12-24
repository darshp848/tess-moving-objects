"""Exposure times: the image header against the NSC DR2 exposure table at Datalab (dateobs, exptime, mjd)."""
import requests,csv,io; from orbit import *
D=json.load(open(W+'places.json')); L={o['expnum']:o for o in D['positions']}
q=lambda s:list(csv.DictReader(io.StringIO(requests.get('https://datalab.noirlab.edu/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s),headers={'User-Agent':'python-astro-client/1.0'},timeout=90).text)))
R=q('SELECT exposure,expnum,dateobs,mjd,exptime FROM nsc_dr2.exposure WHERE expnum IN (%s)'%','.join(map(str,L))); T={}
for r in R:
    o=L[int(r['expnum'])]; m=Time(r['dateobs'],scale='utc').mjd+float(r['exptime'])/2/86400; T[o['image']]=(m-o['mid'])*86400
print('in NSC DR2',len(T),'of',len(L),'largest difference of the middle %.4f s'%max(map(abs,T.values())),'missing',[o['image'] for o in L.values() if o['image'] not in T])
g=[o['time_check_ms'] for o in L.values()]; op=[(Time(o['openshut'],scale='utc').mjd-Time(o['date_obs'],scale='utc').mjd)*86400 for o in L.values() if o.get('openshut')]
print('header: MJD-OBS minus DATE-OBS, MJD-END minus MJD-OBS minus EXPTIME, largest (ms)',np.abs(np.array(g,float)).max(0),'; OPENSHUT minus DATE-OBS (s) %.3f to %.3f'%(min(op),max(op)),len(op)); json.dump(dict(nsc=T,opens=op),open(W+'times.json','w'),indent=1)
