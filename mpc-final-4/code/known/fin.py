import json,csv,requests,io,warnings,numpy as np,core; warnings.filterwarnings('ignore')
from astropy.io.votable import parse
D=core.DL; Z=json.load(open(D/'w84near.json')); rows=[r for r in csv.DictReader(open(D/'web/cadcall.csv')) if r['proposal_id']=='2016B-0288']
E=[]
for r in rows:
    q=[float(x) for x in r['position_bounds_samples'].split()[1:]]; E.append((r['observationID'],float(r['time_bounds_lower'])+2400000.5,(q[0]+q[2])/2,(q[1]+q[5])/2))
c={}; hit=set()
for k,v in Z.items():
    for t in v:
        for n,e,ra,de in E:
            if 0<=t[0]+.0006-e<.008 and np.linalg.norm(core.unit(ra,de)-core.unit(t[1],t[2]))*57.3<1.2: c.setdefault(n,set()).add(k); hit.add(k)
print('objects tied to exposures',len(hit)); print({n:len(x) for n,x in sorted(c.items())})
print('objects within 1.1 deg of 326.99,-28.9:',sum(any(np.linalg.norm(core.unit(326.99,-28.9)-core.unit(t[1],t[2]))*57.3<1.1 for t in v) for v in Z.values()))
P=json.load(open(D/'prog.json'))['exposures_near']; out={}
for u in P:
    r=requests.get('https://datalab.noirlab.edu/sia/nsa',params=dict(POS=f"{u['a35_ra']:.5f},{u['a35_dec']:.5f}",SIZE=.01,VERB=3,MAXREC=8000),headers={'User-Agent':'research-client'},timeout=60); t=list(parse(io.BytesIO(r.content)).iter_tables())[-1].to_table(); tag=u['exp'][4:17]
    x=sorted({(str(a['prodtype']),str(a['proctype']),str(a['date_obs'])[:19],str(a['exptime'])) for a in t if '2016B-0288' in ' '.join(str(a[k]) for k in t.colnames) or tag in str(a['access_url'])}); out[u['exp']]=[q for q in x if q[0]=='image' and q[1] in('Raw','InstCal')]; print(u['exp'],u['dist_deg'],out[u['exp']],flush=True)
json.dump(dict(objects_tied=len(hit),sia=out),open(D/'fin.json','w'))
