"""Bright numbered asteroids over the whole camera field, from SkyBoT. python wide.py headers.json OUT.json KEY RA DEC RADIUS [KEY RA DEC RADIUS...]"""
import sys,json,time,requests,os
from astropy.time import Time
H={r['object']+'_'+r['image']:r for r in json.load(open(sys.argv[1]))};O=sys.argv[2];out=json.load(open(O)) if os.path.exists(O) else {}
a=sys.argv[3:]
for k,ra,de,rd in zip(a[::4],a[1::4],a[2::4],a[3::4]):
    r=H[k]
    if k in out: continue
    for t in range(3):
        try:
            q=requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',params={'-ep':f"{Time(r['middle_utc']).jd:.7f}",'-ra':ra,'-dec':de,'-rd':rd,'-mime':'text','-output':'object','-loc':r['arcs']['stn'],'-filter':1,'-objFilter':'100','-from':'python-client'},timeout=30);break
        except Exception as e: print(k,repr(e)[:70],flush=True);q=None;time.sleep(3)
    if q is None: continue
    B=[[y.strip() for y in l.split('|')] for l in q.text.splitlines() if l and l[0]!='#'];B=[b for b in B if len(b)>5 and b[5] and float(b[5])<20 and b[0].isdigit()];out[k]=B;json.dump(out,open(O,'w'));print(k,len(B),sorted((float(b[5]),b[0],b[2],b[3]) for b in B)[:8],flush=True)
