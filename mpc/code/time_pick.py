# Horizons + chip choice for each exposure
import json,os,sys,re,time,requests,urllib.request
from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(D))
from orbtest import hz
from ident import s,E,get
import numpy as np
os.makedirs(D+'/pk2',exist_ok=True)
NMAX=int(os.environ.get('NMAX',6))
def one(n):
  fn=f'{D}/pk2/{n}.json'
  if os.path.exists(fn) or not os.path.exists(f'{D}/id/{n}.json'): return n,'skip'
  e=E[n]; R=json.load(open(f'{D}/id/{n}.json')); L=[]
  for r in R:
    try: v=float(r[6])
    except: continue
    rate=np.hypot(float(r[7]),float(r[8])); L.append((r[0],v,rate))
  # figure of merit: speed over (10 mas floor + photon error)
  sc=lambda V,rate:rate/np.hypot(0.012,0.012*10**(0.4*(V-20)*0.75+0)*(90/e['ex'])**.5)*(0.3 if V<16.3 else 1)
  L=sorted([l for l in L if 15.8<l[1]<float(os.environ.get('VM',21.2))],key=lambda l:-sc(l[1],l[2]))[:NMAX]
  out=[]
  for nm,V,rate in L:
    num=nm.split()[0]+(';' if nm[0]!='(' else '')
    for k in range(4):
      try: x=hz(num if nm[0]!='(' else 'DES='+nm.strip('()')+';',[e['mjd']],q='1,3,9,36')[0]; break
      except Exception as ex: x=None; err=str(ex)[:80]; time.sleep(3*(k+1))
    if x is None: print(n,nm,err); continue
    ra,de=float(x[3]),float(x[4]); g=lambda s:float(s) if s.strip() not in('','n.a.') else None
    o=dict(name=nm,ra=ra,dec=de,rra=float(x[5]),rde=float(x[6]),V=g(x[7]) or V,s3ra=g(x[9]),s3de=g(x[10]),chips=[])
    if (o['s3ra'] or 9)>float(os.environ.get('S3',0.15)): continue
    for y in ('ls-dr10','ls-dr11'):
      r=get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=ra,dec=de,layer=y))
      if r is None: continue
      m=re.findall(r'/viewer/ccd/%s/(decam-%s-\w+)'%(y,n),r.text)
      if m: o['chips']=[y,m[0]]; break
    out.append(o)
  json.dump(out,open(fn,'w'),indent=1); return n,[(o['name'],round(o['V'],1),round(float(np.hypot(o['rra'],o['rde'])),1),o['s3ra'],o['chips'][1:]) for o in out]
if __name__=='__main__':
  L=sys.argv[1:]
  with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,L): print(*r,time.strftime('%H:%M:%S'),flush=True)
