"""Known numbered asteroids in each chosen exposure (JPL sb_ident, two passes)."""
import json,os,requests,time
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
s=requests.Session(); s.headers['User-Agent']='astro-research-client/1.0'
def sx(v,k): v=abs(v); a=int(v); b=int((v-a)*60); return f'{a:02d}-{b:02d}-{((v-a)*60-b)*60:05.2f}'
def f(e):
    fn=f"id/{e['exp']}.json"
    if os.path.exists(fn): return e['exp'],'have'
    t=Time(e['mjdobs']+(e['ex']+1.05)/2/86400,format='mjd').isot[:19]; t0=time.time()
    p={'sb-kind':'a','sb-ns':'n','mpc-code':'W84','obs-time':t,'fov-ra-center':sx(e['ra']/15,0),'fov-dec-center':('M' if e['dec']<0 else '')+sx(e['dec'],0),'fov-ra-hwidth':1.0,'fov-dec-hwidth':0.9,'two-pass':'true','vmag-lim':22.8,'suppress-first-pass':'true'}
    for k in range(5):
        try:
            r=s.get('https://ssd-api.jpl.nasa.gov/sb_ident.api',params=p,timeout=(20,140))
            if r.status_code==200:
                j=r.json(); rows=j.get('data_second_pass') or []; json.dump(dict(fields=j.get('fields_second'),rows=rows),open(fn,'w')); return e['exp'],len(rows),round(time.time()-t0)
            err=r.status_code,r.text[:100]
        except Exception as x: err=str(x)[:100]
        print("retry",e["exp"],err,flush=True); time.sleep(8*(k+1))
    return e['exp'],'FAIL',err
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(f,json.load(open('exp.json'))): print(time.strftime('%H:%M:%S'),*r,flush=True)
