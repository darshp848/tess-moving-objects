"""SkyBoT within 6 arcmin of the added places on the nights left open. python sky4.py arcs.json"""
import sys,json,time,requests;from astropy.time import Time
P={p['image']:p for o in json.load(open(sys.argv[1])).values() if isinstance(o,dict) for p in o.get('positions',[])}
for k in('decam-193623-N20','decam-862902-N3','decam-960161-S26','decam-1320908-N18','c4d_150308_025451'):
    p=P[k]
    for t in range(3):
        try: q=requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',params={'-ep':f"{Time(p['utc_mid'].rstrip('Z')).jd:.7f}",'-ra':p['ra_deg'],'-dec':p['dec_deg'],'-rd':.1,'-mime':'text','-output':'object','-loc':p['stn'],'-filter':0,'-objFilter':'111','-from':'python-client'},timeout=12);print(k,q.status_code,[(l.split('|')[1].strip(),l.split('|')[5].strip(),l.split('|')[7].strip()) for l in q.text.splitlines() if l and l[0]!='#'],flush=True);break
        except Exception as e: print(k,repr(e)[:50],flush=True);time.sleep(3)
