"""G6a: every asteroid or comet to V 22.5 within 10 arcmin of the place at mid-sector (seen from Earth's centre; TESS moves a body
at 1.5 au by up to 5 arcmin), JPL sb_ident two-pass. Motion compared with the peak's. usage: asteroids.py PEAKS.pkl OUT.json"""
import pickle,sys,json,time,numpy as np,requests
from astropy.time import Time
from repeats import T
D=pickle.load(open(sys.argv[1],'rb')); P=D['P']; out={}
def hms(v): v=(v%360)/15; return '%02d-%02d-%05.2f'%(int(v),int(v%1*60),v*60%1*60)
def dms(v): s='M' if v<0 else ''; v=abs(v); return s+'%02d-%02d-%04.1f'%(int(v),int(v%1*60),v*60%1*60)
for name,L in T.items():
    for f,m,x,y in L:
        q=[p for p in P if p['key']==(f,m) and p['dir']=='fwd' and np.hypot(p['h']['x']-x,p['h']['y']-y)<1.5]
        if not q: out[f'{name} {f}']=None; continue
        l=q[0]['line']; tm=(l['start']+l['stop'])/2; b=10/60; ra,de=l['ra'],l['dec']; c=np.cos(np.radians(de)); rows={}; fd=None
        for kind in 'ac':
            p={'sb-kind':kind,'mpc-code':'500','obs-time':Time(tm,format='jd',scale='tdb').utc.strftime('%Y-%m-%d_%H:%M:%S'),'fov-ra-lim':hms(ra-b/c)+','+hms(ra+b/c),'fov-dec-lim':dms(de-b)+','+dms(de+b),'two-pass':'true','vmag-lim':'22.5','mag-required':'false' if kind=='c' else 'true'}
            for i in range(5):
                try: r=requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=p,headers={'User-Agent':'research-script/1.0'},timeout=300); j=r.json(); assert 'code' not in j,j; break
                except Exception as e: print('retry',repr(e)[:150]); time.sleep(3+3*i); j=None
            if j is None: rows[kind]=None; continue
            fd=j.get('fields_second',fd); rows[kind]=j.get('data_second_pass',[]); rows[kind+'_first']=j.get('n_first_pass')
        hit=[]
        if rows.get('a') is not None:
            for w in (rows['a'] or [])+(rows.get('c') or []): hit.append(dict(zip(fd,w)))
        rate=np.array([l['rate_ra'],l['rate_dec']]); out[f'{name} {f}']=dict(ra=ra,dec=de,jd=tm,rate_arcsec_day=rate.tolist(),hits=hit,n_first={k:rows.get(k+'_first') for k in 'ac'},ok={k:rows.get(k) is not None for k in 'ac'})
        print(name,f,'%.4f %.4f'%(ra,de),Time(tm,format='jd').iso[:16],'rate "/d',rate.round(1),'bodies',len(hit),{k:rows.get(k+'_first') for k in 'ac'},flush=True)
        for h in hit: print('   ',{k:h[k] for k in h if k!='x'})
json.dump(out,open(sys.argv[2],'w'),indent=1,default=float)
