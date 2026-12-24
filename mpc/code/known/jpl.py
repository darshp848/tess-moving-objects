"""JPL sb_ident (asteroids and comets) and SkyBoT at each claimed place and time, seen from W84. Control: listed bodies are measured in the same images against Horizons (code of each object). One request at a time per service. Arguments: object, extra 'mjd,ra,dec;...', jpl or sky."""
import json,sys,time,requests,re,numpy as np; from path import *; from astropy.time import Time
MODE=sys.argv[3] if len(sys.argv)>3 else 'jpl'
H={'User-Agent':'python-astro-client/1.0'}; k=sys.argv[1]; T={}; import glob; R={e['name']:e for f in glob.glob(S+'shared/img/list_*.json') for e in json.load(open(f))}
C={o['image']:o for o in json.load(open(S+'shared/claimed.json'))[k]}
P=Path(*states()[k])
for n,o in C.items():
    # nominal time from the listing (start), else skip; one per night
    p=R.get(n)
    if p: T.setdefault(n[4:10],(p['mjd']+p['exptime']/2/86400,o['ra'],o['dec'],n))
if len(sys.argv)>2 and sys.argv[2]:
    T={}   # only the extra places; the rows are added to the file
    for q in sys.argv[2].split(';'): m,a,d=map(float,q.split(',')); T[Time(m,format='mjd').strftime('%y%m%d')]=(m,a,d,'extra')
hm=lambda v:f'{int(v):02d}-{int(v%1*60):02d}-{(v*60%1)*60:05.2f}'
def ask(u,p,t=280):
    for i in range(3):
        try:
            r=requests.get(u,params=p,headers=H,timeout=t)
            if r.status_code==200: return r
            e=r.status_code,r.text[:100]
        except Exception as x: e=repr(x)[:100]
        time.sleep(8*(i+1))
    return e
out=json.load(open(S+f'known/{MODE}_{k}.json')) if len(sys.argv)>2 and sys.argv[2] else []
out=[r for r in out if r['night'] not in T]
for nt,(m,ra,de,n) in sorted(T.items()):
    t=Time(m,format='mjd'); hw=.15; row=dict(night=nt,image=n,mjd=m,ra=ra,dec=de)
    q={'mpc-code':'W84','obs-time':t.strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-center':hm(ra/15),'fov-dec-center':('M' if de<0 else '')+hm(abs(de)),'fov-ra-hwidth':'%.4f'%(hw/np.cos(np.radians(de))),'fov-dec-hwidth':'%.4f'%hw,'two-pass':'true','suppress-first-pass':'true'}
    for kind in (('ac',) if MODE!='sky' else ()):
        r=ask('https://ssd-api.jpl.nasa.gov/sb_ident.api',q); 
        if isinstance(r,tuple) or isinstance(r,str): row['jpl_'+kind]='NO ANSWER '+str(r); continue
        j=r.json(); d=j.get('data_second_pass'); f=j.get('fields_second',[])
        if d is None: row['jpl_'+kind]='0 listed' if j.get('warning')=='no matching records' else 'no list: '+str({z:v for z,v in j.items() if z not in('signature',) and len(str(v))<200})[:300]; continue
        L=[]
        for v in d:
            z=dict(zip(f,v)); nm=v[0]; 
            try: a,b=float(v[3].replace("'",'')) if v[3][0]!=' ' else 0,0
            except Exception: a=0
            s=float(v[5]) if len(v)>5 else np.nan; L.append((s,nm.strip(),v[6].strip(),v[7],v[8]))
        L.sort(); row['jpl_'+kind]=dict(n=len(L),fields=f,nearest=L[:3])
    if MODE=='jpl': r=(0,'not asked here')
    else: r=ask('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',{'-ep':'%.6f'%t.utc.jd,'-ra':ra,'-dec':de,'-rs':600,'-mime':'text','-output':'object','-loc':'W84','-filter':0,'-objFilter':'111','-refsys':'EQJ2000','-from':'python'})
    if isinstance(r,tuple) or isinstance(r,str): row['skybot']='NO ANSWER '+str(r)
    else:
        L=[[x.strip() for x in l.split('|')] for l in r.text.splitlines() if l.strip() and l[0]!='#']; L=[l for l in L if len(l)>7]; row['skybot']=dict(n=len(L),nearest=sorted([(float(l[7]),l[1],l[5],l[6]) for l in L])[:3]) if L else r.text[-160:]
    out.append(row); print(json.dumps(row)[:900],flush=True); json.dump(out,open(S+f'known/{MODE}_{k}.json','w'),indent=1)
