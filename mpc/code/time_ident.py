# known asteroids in each DECam field (JPL sb_ident two-pass), then Horizons places, rates, errors
import json,os,sys,requests,time,re
from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); E=json.load(open(D+'/exp.json'))
s=requests.Session(); s.headers['User-Agent']='astro-research-client/1.0'
A19='729408 729409 729420 729421 815947 816646 817040 817041 823875 928666'.split()
os.makedirs(D+'/id',exist_ok=True)
def get(u,p):
  for k in range(5):
    try:
      r=s.get(u,params=p,timeout=150)
      if r.status_code==200: return r
    except Exception as e: pass
    time.sleep(5*(k+1))
  return None
def f(n):
  fn=f'{D}/id/{n}.json'
  if os.path.exists(fn): return n,'have'
  e=E[n]; h=e['ra']/15; hh=int(h); mm=int((h-hh)*60); ss=((h-hh)*60-mm)*60
  d=abs(e['dec']); dd=int(d); dm=int((d-dd)*60); ds=((d-dd)*60-dm)*60
  r=get('https://ssd-api.jpl.nasa.gov/sb_ident.api',{'sb-kind':'a','sb-ns':'n','mpc-code':'W84','obs-time':e['mid'][:19],'fov-ra-center':f'{hh:02d}-{mm:02d}-{ss:05.2f}','fov-dec-center':f"{'M' if e['dec']<0 else ''}{dd:02d}-{dm:02d}-{ds:05.2f}",'fov-ra-hwidth':1.1,'fov-dec-hwidth':1.0,'two-pass':'true','vmag-lim':21.3,'suppress-first-pass':'true'})
  if r is None: return n,'FAIL'
  j=r.json(); rows=j.get('data_second_pass') or []
  json.dump(rows,open(fn,'w')); return n,len(rows)
if __name__=='__main__':
  L=A19+[n for n in E if n not in A19]
  with ThreadPoolExecutor(3) as ex:
    for r in ex.map(f,L): print(*r,time.strftime('%H:%M:%S'),flush=True)
