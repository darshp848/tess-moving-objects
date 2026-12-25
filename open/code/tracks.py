"""Sky tracks of the 64 open peaks, rebuilt from the path the search summed (delta, va, vb in the frame of the tile).
Usage: python tracks.py GATHER.json OUT.json WORKTREES   (needs the lead's `search` package on PYTHONPATH and TESS_KNOWN_CACHE)
Nine points per track, times at the solar-system barycentre as in the peak files."""
import sys, json, numpy as np
from concurrent.futures import ThreadPoolExecutor
from search import geom, known
J = json.load(open(sys.argv[1])); known.mids()
def path(w, h, g, tr, hs):
    class Ob:
        def __call__(s, t): v = hs(t); return v[0] if np.ndim(t) == 0 else v
    T = geom.Tile(w, h['tx'] + 128, h['ty'] + 128, g, Ob(), tr); q = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]
    miss = np.abs(q[[0, -1]] - np.array(h['ends'])).max(); i = np.linspace(0, 59, 9); p = np.stack([np.interp(i, np.arange(60), q[:, j]) for j in (0, 1)], 1); return q, w.all_pix2world(p, 0), i, miss
def one(r):
    b = max(r['found'], key=lambda f: len(f[2]))[2]; h = b; s, c, k = r['s'], r['c'], r['k']
    f = known.field(s, c, k); w = known.wcs_of(f)
    O = known.tess(s); u = known.sky2unit(*w.all_pix2world([[r['x'], r['y']]], 0)[0]); u = np.ravel(u)
    tr0 = r['tref']; a, e = f['t0'], f['t1']; hs = lambda t: O(t) - known.sun_state(np.atleast_1d(t) + 2457000)[0]   # heliocentric
    best = None
    for half in np.arange(8, 15.6, .05):                      # the half length of the field in time is the one that meets the saved ends
        g = np.linspace(tr0 - half, tr0 + half, 60); q, sk, i, miss = path(w, h, g, tr0, hs)
        if best is None or miss < best[3]: best = (q, sk, i, miss, g)
    q, sk, i, miss, g = best
    o = dict(no=r['no'], name=r['name'], sector=s, cam=c, ccd=k, mode=r['mode'], x=r['x'], y=r['y'], z=h['z'], half=h['half'], delta=h['delta'], V=(h.get('vet') or {}).get('V'), tref=r['tref'], half_days=round(float((g[-1]-g[0])/2),2), end_miss_px=round(float(miss), 2),
             track=dict(btjd=np.interp(i, np.arange(60), g).tolist(), ra=sk[:, 0].tolist(), dec=sk[:, 1].tolist()))
    for f_ in r['found']:
        if 'track' in f_[2]:
            t = f_[2]['track']; ra = np.interp(t['btjd'], o['track']['btjd'], np.unwrap(o['track']['ra'], period=360)); de = np.interp(t['btjd'], o['track']['btjd'], o['track']['dec'])
            o['vs_file_arcsec'] = round(float(np.hypot(((ra - t['ra'] + 180) % 360 - 180) * np.cos(np.radians(de)), de - t['dec']).max() * 3600), 1); o['track'] = t; break
    return o
for r in J:
    for n, _, _ in r['found']:
        d = json.load(open(sys.argv[3] + '/' + n))
        if isinstance(d, dict) and 'tref' in d: r['tref'] = d['tref']; break
    if 'tref' not in r: print('no tref', r['no'])
L = [one(r) for r in J]
json.dump(L, open(sys.argv[2], 'w'), indent=0)
for o in L: print(o['no'], o['name'], 'end miss px', o['end_miss_px'], o['half_days'], 'vs file "', o.get('vs_file_arcsec'), 'V', o['V'] and round(o['V'], 2), 'RA %.3f Dec %.3f' % (o['track']['ra'][4], o['track']['dec'][4]))
