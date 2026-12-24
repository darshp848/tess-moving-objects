"""Choose known objects by the rule in BENCH-RULES.md and store their Minor Planet Center records."""
import json,random,time,requests,collections
S=requests.Session(); S.headers['User-Agent']='astro-research-client/1.0'
D=json.load(open('sbdb.json')); F=D['fields']; R=[dict(zip(F,r)) for r in D['data']]
R=[r for r in R if r['pdes'].isdigit() and r['pdes']!='134340' and r['last_obs']>='2020']
random.Random(20261224).shuffle(R); head=[r for r in R if r['pdes'] in('879991','508338','612242')]
D2=requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api',params={'fields':'full_name,pdes,a,e,i,q,H,n_obs_used,first_obs,last_obs,condition_code','sb-cdata':'{"AND":["q|GT|12","n_obs_used|GT|30","condition_code|LT|5"]}'},timeout=60).json()
A=[dict(zip(D2['fields'],r)) for r in D2['data']]
import re
A=[r for r in A if (m:=re.search(r'\((20\d\d) [A-Z]',r['full_name'])) and 2012<=int(m[1])<=2019 and r['last_obs']>='2018' and r['first_obs']<'2016' and r['pdes'] not in('879991','508338','612242')]
random.Random(20261224).shuffle(A); print(len(A)); R=head+A; out={}
from concurrent.futures import ThreadPoolExecutor
def get(r):
    for t in range(2):
        try:
            q=S.get('https://data.minorplanetcenter.net/api/get-obs',json=dict(desigs=[r['pdes']],output_format=['ADES_DF']),timeout=25)
            if q.status_code==200: return q.json()[0].get('ADES_DF') or []
        except Exception as e: pass
        time.sleep(4)
    return None
for i in range(0,280,20):
    if len(out)>=14: break
    B=R[i:i+20]
    with ThreadPoolExecutor(4) as p: G=list(p.map(get,B))
    for r,g in zip(B,G):
        if g is None: print(r['pdes'],'no answer'); continue
        O=[o for o in g if o.get('stn')=='W84' and o.get('ra')]; n=len({(o.get('obstime') or o.get('obsTime'))[:10] for o in O})
        if n>=12 and len(out)<14: out[r['pdes']]=dict(info=r,obs=O); print(r['full_name'],len(O),n,flush=True)
    json.dump(out,open('objects.json','w')); print(i+20,len(out),flush=True)
