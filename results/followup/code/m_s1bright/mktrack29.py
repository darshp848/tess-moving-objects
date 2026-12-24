"""S29 1-1 path (worker B's hit) as sky places at the spacecraft times, every 3 days, with the detector position."""
import json,sys,numpy as np
sys.path.insert(0,'.')
from search import geom,known
h=json.load(open('/home/user/s1bright_data/out/b_orbit.json'))['hit']; t=json.load(open('/home/user/s1bright_data/out/b_tracks.json'))[1]['line']; q=known.field(29,1,1); w=known.wcs_of(q); a,b=q['t0'],q['t1']; print(a,b,t); ts=np.linspace(a+.3,b-.3,41); tr=(a+b)/2
from scipy.interpolate import CubicSpline
O=known.tess(29); s=lambda x:np.array([known.sun_state(np.atleast_1d(v)+2457000)[0][0] for v in np.atleast_1d(x)])
f=lambda x:(O(x)-s(x)) if np.ndim(x) else (O(x)-s(x)[0])
T=geom.Tile(w,h['tx']+128,h['ty']+128,ts,f,tr); p=T.path(h['delta'],h['va'],h['vb'])+[h['x'],h['y']]; k=w.all_pix2world(p,0); json.dump(dict(btjd=ts.tolist(),ra=k[:,0].tolist(),dec=k[:,1].tolist(),px=p.tolist()),open('/home/user/s1bright_data/out/track29.json','w')); print(p[::8].round(1).tolist(),k[::8].round(4).tolist())
