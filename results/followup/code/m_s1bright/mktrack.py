"""Fine sky track of the peak from its five fitted numbers (run inside a CODE worktree, read only)."""
import json, sys, numpy as np
sys.path.insert(0,'.')
from search import geom, load
d='data/small/s0001_1_2/'; meta=json.load(open(d+'meta.json')); w=load.get_wcs(meta); tb=np.array([b['btjd'] for b in meta['bins']]); obs=geom.observer(tb); r=json.load(open('/home/user/tess-moving-objects/results/part-b/s0001_1_2.json')); h=max(r['peaks']['fwd'],key=lambda h:h['z']); tr=r['tref']
ts=np.linspace(tb.min(),tb.max(),111); T=geom.Tile(w,h['tx']+128,h['ty']+128,ts,obs,tr); p=T.path(h['delta'],h['va'],h['vb'])+[h['x'],h['y']]; s=w.all_pix2world(p,0)
json.dump(dict(btjd=ts.tolist(),ra=s[:,0].tolist(),dec=s[:,1].tolist(),px=p.tolist(),z=h['z'],delta=h['delta']),open('/home/user/s1bright_data/out/track.json','w')); on=p[:,0]>0; print('last time on CCD',ts[on].max(),p[on][-1],'first',ts[0],p[0]); print(s[55],ts[55])
