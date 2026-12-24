import sys,json,numpy as np;sys.path.insert(0,'/home/user/tess-moving-objects');sys.path.insert(0,'/home/user/tess-moving-objects/tools/c')
import link
from from_peak import Small,convert
from search import cuts
def tr(d,mode,x,y,sg=None):
  F=Small('data/'+d,mode);P=json.load(open(f'data/{d}/peaks_{mode}_fwd.json'))
  h=min((h for v in P.values() for h in v['hits']),key=lambda h:np.hypot(h['x']-x,h['y']-y));print(d,round(h['x'],1),round(h['y'],1),h['z'],cuts.good(h),cuts.stats(h)['chi'])
  return convert(F,h,sg)
a=tr('s0019_1_4','slow',71.9,1900.3)
for xx,yy in ((717.9,1544.3),(183.3,1574.1),(532.3,1609.2)):
  b=tr('s0059_1_4','slow',xx,yy);r=link.fit([a,b]);print({k:round(float(r[k]),3) for k in ('chi2','dof','prob','r','a','e','i')},link.verdict(r))
