import requests,csv,io,sys
from collections import Counter
for ra,de,n in ((211.27,-30.09,'May'),(208.8,-29.32,'Jun'),(207.1,-28.48,'Jul'),(213.74,-30.54,'Apr'),(217.0,-30.45,'Feb')):
    r=requests.get('https://api.skymapper.nci.org.au/public/siap/dr4/query',params=dict(POS=f'{ra},{de}',SIZE='0.05',FORMAT='ALL',INTERSECT='covers',RESPONSEFORMAT='CSV'),timeout=90); 
    L=list(csv.DictReader(io.StringIO(r.text))) if r.ok else []; print(n,r.status_code,len(L),L[0].keys() if L and n=='May' else r.text[:80] if not L else '')
    k=[x for x in L if 58500<float(x.get('mjd_obs',x.get('mean_mjd',0)) or 0)<58720]; print([(round(float(x.get('mjd_obs',x.get('mean_mjd',0))),2),x.get('band'),x.get('exptime')) for x in k][:40])
