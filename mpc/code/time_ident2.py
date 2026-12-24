# deeper list (V<22.2, numbered and unnumbered) for fields with few asteroids; merged into id/
import sys,json,time
from ident import *
def f2(n):
  if not os.path.exists(f'{D}/id/{n}.json') or os.path.exists(f'{D}/id/{n}.deep'): return n,'skip'
  e=E[n]; h=e['ra']/15; hh=int(h); mm=int((h-hh)*60); ss=((h-hh)*60-mm)*60; d=abs(e['dec']); dd=int(d); dm=int((d-dd)*60); ds=((d-dd)*60-dm)*60; rows=[]
  for ns in ('n','u'):
    r=get('https://ssd-api.jpl.nasa.gov/sb_ident.api',{'sb-kind':'a','sb-ns':ns,'mpc-code':'W84','obs-time':e['mid'][:19],'fov-ra-center':f'{hh:02d}-{mm:02d}-{ss:05.2f}','fov-dec-center':f"M{dd:02d}-{dm:02d}-{ds:05.2f}",'fov-ra-hwidth':1.1,'fov-dec-hwidth':1.0,'two-pass':'true','vmag-lim':22.0,'suppress-first-pass':'true'})
    if r is None: return n,'FAIL'
    rows+=r.json().get('data_second_pass') or []
  json.dump(rows,open(f'{D}/id/{n}.json','w')); open(f'{D}/id/{n}.deep','w').write('1'); return n,len(rows)
for n in sys.argv[1:]: print(*f2(n),time.strftime('%H:%M:%S'),flush=True)
