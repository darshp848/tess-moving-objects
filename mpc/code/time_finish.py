# add the frame-common error found from the spread of the 38 results; rewrite the three JSON files
import json,os,numpy as np
from scipy.optimize import brentq
D=os.path.dirname(os.path.abspath(__file__)); J={k:json.load(open(f'{D}/{k}.json')) for k in('A19','A27','A32')}
L=[o for k in J for o in J[k] if o['dt_s'] is not None]
for o in L: o.setdefault('dt_err_internal_s',o['dt_err_s'])
a=np.array([(o['dt_s'],o['dt_err_internal_s']) for o in L])
def f(s):
  w=1/(a[:,1]**2+s*s); m=(a[:,0]*w).sum()/w.sum(); return ((a[:,0]-m)**2*w).sum()-(len(a)-1),m,w.sum()**-.5
s=brentq(lambda q:f(q)[0],0,5); print('extra per-frame sigma',round(s,2),'mean',f(s)[1:])
for o in L:
  e=float(np.hypot(o['dt_err_internal_s'],s)); o['dt_err_s']=round(e,2); o['detectable_3sigma_s']=round(3*e,1); n=o['note'].replace('; differs by more than 3 sigma from the 0.5 s expected from the shutter','').replace('; weak test','')
  if e>3: n+='; weak test'
  z=(o['dt_s']-.52)/e; zi=(o['dt_s']-.52)/o['dt_err_internal_s']
  if abs(zi)>3: n+=f'; {abs(zi):.1f} sigma from the expected +0.5 s with the internal error, {abs(z):.1f} sigma with the full error'
  o['note']=n; o['frame_common_sigma_s']=round(s,2); o['dt_minus_shutter_0p52_s']=round(o['dt_s']-.52,2)
for k in J:
  json.dump(J[k],open(f'{D}/{k}.json','w'),indent=1)
  for o in J[k]: print(k,o['expnum'],o['band'],len(o['asteroids']),o['dt_s'],o['dt_err_internal_s'],o['dt_err_s'],o['detectable_3sigma_s'],o['openshut_minus_dateobs_s'],o['mjdend_mid_minus_mid_s'],o['note'][-75:])
