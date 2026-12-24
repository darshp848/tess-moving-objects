import sys,json,subprocess,numpy as np;sys.path.insert(0,'/home/user/tess-moving-objects')
from methods import forced
import search,link
from search import known
G=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True,cwd='/home/user/tess-moving-objects').stdout
def tr(txt,x,s,c,k):
  r=json.loads(txt);h=[h for h in r['peaks']['fwd'] if abs(h['x']-x)<1][0];hd=known.field(s,c,k);F=forced.Small(s,c,k,np.linspace(hd['t0']+.06,hd['t1']-.06,200));F.tref=r['tref'];return forced.track(F,h)
a=tr(G('show','origin/survey-b:results/part-b/s0017_1_3_slow.json'),955.9,17,1,3)
for f in ('s0043_1_2_slow.json','s0043_1_2.json'):
  R=json.load(open('results/part-epoch2/'+f))
  for h in R['peaks']['fwd']:
    if not h['good'] or h.get('known'): continue
    b=tr(json.dumps(R),h['x'],43,1,2);r=link.fit([a,b])
    if r is None: continue
    if link.verdict(r)=='LINK' or abs(h['x']-1753)<1: print(f,round(h['z'],1),round(h['x']),round(h['y']),{k:round(float(r[k]),4) for k in('chi2','dof','prob','r','a','e','i','q')},link.verdict(r)); json.dump([a,b],open('/tmp/s17tracks.json','w')) if abs(h['x']-1753)<1 else 0
