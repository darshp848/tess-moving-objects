"""Name the links: JPL small-body identification near one detection, then the Gaia-centred track from Horizons."""
import sys,json,pickle,time,urllib.request,urllib.parse,numpy as np
from concurrent.futures import ThreadPoolExecutor
def get(u,p):
    for a in range(4):
        try: return urllib.request.urlopen(u+'?'+urllib.parse.urlencode(p),timeout=60).read().decode()
        except Exception as e: time.sleep(4*2**a); err=e
    return '{"error":"%s"}'%str(err).replace('"','')[:80]
def hms(x): s=x/15*3600; return f"{int(s//3600):02d}-{int(s%3600//60):02d}-{s%60:05.2f}"
def dms(x): a=abs(x)*3600; return ('M' if x<0 else '')+f"{int(a//3600):02d}-{int(a%3600//60):02d}-{a%60:05.2f}"
def cand(d,i):
    from astropy.time import Time
    t=Time(d['jd'][i],format='jd').strftime('%Y-%m-%d_%H:%M:%S'); ra=d['ra'][i]%360
    j=json.loads(get('https://ssd-api.jpl.nasa.gov/sb_ident.api',{'mpc-code':'500','obs-time':t,'fov-ra-center':hms(ra),'fov-dec-center':dms(d['dec'][i]),'fov-ra-hwidth':'0.35','fov-dec-hwidth':'0.35','two-pass':'true','suppress-first-pass':'true','mag-required':'true','vmag-lim':'23'}))
    F=j.get('fields_second',[]); return [r[0] for r in j.get('data_second_pass',[])],j.get('error') or j.get('message')
def horizon(name,jds):
    import re
    m=re.search(r'^\s*(\d+)\s',name+' '); des=(m[1]+';') if m and '(' in name and not name.strip().startswith('(') else 'DES='+re.search(r'\(([^)]*)\)',name)[1]+';' if '(' in name else name.split()[0]+';'
    p=dict(format='text',COMMAND=f"'{des}'",OBJ_DATA='NO',EPHEM_TYPE='OBSERVER',CENTER="'500@-139479'",TLIST=' '.join(f"'{x:.6f}'" for x in jds),TLIST_TYPE='JD',TIME_TYPE='TT',QUANTITIES="'1,9'",ANG_FORMAT='DEG',CSV_FORMAT='YES',EXTRA_PREC='YES')
    t=get('https://ssd.jpl.nasa.gov/api/horizons.api',p)
    if '$$SOE' not in t: return None
    L=t[t.index('$$SOE')+6:t.index('$$EOE')].strip().split('\n'); return np.array([[float(l.split(',')[3]),float(l.split(',')[4])] for l in L])
def name(d,f):
    ix=np.asarray(f[7]); c,msg=cand(d,ix[0]); 
    import re
    best=(9e9,None)
    for n in c[:0]: pass
    k=ix[[0,len(ix)//2,-1]]; 
    for n in c:
        h=horizon(n,d['jd'][k])
        if h is None: continue
        x=((d['ra'][k]-h[:,0]+180)%360-180)*np.cos(np.radians(d['dec'][k]))*3600;y=(d['dec'][k]-h[:,1])*3600; s=np.hypot(x,y).max()
        if s<best[0]: best=(s,n)
        if s<3: break
    return best,len(c),msg
if __name__=='__main__':
    d=dict(np.load(sys.argv[1]));F=pickle.load(open(sys.argv[2],'rb')); mv=int(sys.argv[4]) if len(sys.argv)>4 else 3
    G=[f for f in F if f[1]>=mv]
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda f:name(d,f),G))
    out=[]
    for f,(b,n,msg) in zip(G,R):
        print(f"n {f[0]:3d} vis {f[1]:2d} chi {f[2]:.2f} r {f[3]:.2f} a {f[4]:.2f} G {21-np.median(d['g'][f[7]])/64:.2f} | {b[1]} off {b[0]:.2f} arcsec (of {n}) {msg or ''}",flush=True); out.append(dict(n=f[0],vis=f[1],chi=float(f[2]),r=float(f[3]),a=float(f[4]),name=b[1],off=b[0]))
    json.dump(out,open(sys.argv[3],'w'),indent=0)
