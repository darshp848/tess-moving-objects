"""One peak against every peak of another field, one orbit per pair. one_peak_pairs.py FIELD MODE X Y FIELD2 MODE2 [vmin vmax]   run like pair.py"""
import sys, numpy as np
a=sys.argv[1:]; sys.argv=['x']
import third, lite, json
from lite import link
t0=third.track(a[0],a[1],float(a[2]),float(a[3])); J=lite.collect()[a[4],a[5]]['json']; n=0
for h in J['peaks']['fwd']:
    if not h['good'] or h['z']<6.5: continue
    v=np.hypot(h['vx'],h['vy'])
    if len(a)>6 and not float(a[6])<=v<=float(a[7]): continue
    q=link.fit(sorted([t0,third.track(a[4],a[5],h['x'],h['y'])],key=lambda t:t['line']['start'])); n+=1; vd=link.verdict(q)
    if vd=='LINK' or q['prob']>1e-3: print(round(h['z'],1),round(h['x']),round(h['y']),round(v,1),vd,'chi2 %.1f prob %.3f r %.1f a %.1f'%(q['chi2'],q['prob'],q['r'],q['a']))
print(n,'tried')
