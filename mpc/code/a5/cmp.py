import json,sys; sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code/a5'); from m5 import *; import os
A=json.load(open(S5+'code1_locked.json'))['m']; B={p['image']:p for p in json.load(open(P0+'/../code2/A5.json'))['positions']}
for k,a in A.items():
    b=B.get(k)
    if not b: print(k,'no code 2'); continue
    dE=(b['ra_deg']-a['ra'])*np.cos(np.radians(a['dec']))*3600; dN=(b['dec_deg']-a['dec'])*3600; print(k,'%+.3f %+.3f sig %.1f %.1f | S/N %.1f %.1f width %.2f %.2f mag %.2f %s'%(dE,dN,dE/a['e_ra'],dN/a['e_dec'],a['sn'],b['sn'],a['width'],b['width_ratio'],a['mag'],b.get('mag')))
