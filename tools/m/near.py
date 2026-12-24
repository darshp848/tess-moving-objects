"""Quick look for known objects around the unmatched forward peaks of one finished field. Not the full check (session K).

  cd CODE worktree; python near.py sSSSS_C_D [zmin]

Uses the orbits the pipeline already integrated to mid-sector (all MPC orbits and JPL comets kept by search/known.py), moved to the
time of the peak in a straight line (a few days at most), seen from TESS. For every unmatched peak it prints the closest comets within
2 deg, whatever their catalogue brightness, and every body farther than 3.5 au from the Sun within 12 arcmin.
"""
import json, sys, numpy as np
sys.path.insert(0, '.')
from search import geom, load, known
AU = 149597870.7; name = sys.argv[1]; zmin = float(sys.argv[2]) if len(sys.argv) > 2 else 7.5; sec = int(name[1:5])
meta = json.load(open(f'data/small/{name}/meta.json')); w = load.get_wcs(meta); t = np.array([b['btjd'] for b in meta['bins']]); obs = geom.observer(t)
S = np.asarray(known.states(sec)); z = np.load(known.CACHE / 'orbits.npz', mmap_mode=None); kind = z['kind']; H = z['H']; G = z['G']; T0 = known.mids()[sec]; O = known.tess(sec)
s0 = known.sun_state(T0)[0].ravel()[:3]; r0 = np.linalg.norm(S[:3] - s0[:, None], axis=0); far = np.where((r0 > 3.5) | (kind == 1))[0]; S = S[:, far]; kind = kind[far]; H = H[far]; G = G[far]; nm = z['name'][far]


def seen(btjd):
    o = O(btjd).ravel(); X = S[:3] + S[3:] * (btjd + 2457000 - T0); d = np.linalg.norm(X - o[:, None], axis=0); U = X - S[3:] * d / known.CLIGHT - o[:, None]
    ra, de = known.unit2sky(U / np.linalg.norm(U, axis=0)); return ra, de, d


out = []
for m, f in (('fast', name), ('slow', name + '_slow')):
    r = json.load(open(f'results/part-b/{f}.json'))
    for h in r['peaks']['fwd']:
        if not h['good'] or h['z'] < zmin or h.get('known'): continue
        x, y = [int(np.clip(h[k], 0, 2047)) // 256 * 256 + 128 for k in 'xy']; tr = r['tref']; ts = np.array([tr - .5, tr + .5, tr]); T = geom.Tile(w, x, y, ts, obs, tr)
        s = w.all_pix2world(T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']], 0); c = np.cos(np.radians(s[2, 1])); mv = (s[1, 0] - s[0, 0]) * c * 150, (s[1, 1] - s[0, 1]) * 150
        ra, de, d = seen(tr); a1, d1, _ = seen(tr - .5); a2, d2, _ = seen(tr + .5); sep = np.hypot((ra - s[2, 0] + 180) % 360 - 180, 0) * c; sep = np.hypot(sep, de - s[2, 1])
        print(f"\n{f} z {h['z']:.1f} x {h['x']:.1f} y {h['y']:.1f}  RA {s[2, 0]:.4f} Dec {s[2, 1]:.4f} at BTJD {tr:.3f}, motion {mv[0]:.2f}, {mv[1]:.2f} arcsec/h (RA cos Dec, Dec)")
        ic = [i for i in np.where((kind == 1) & (sep < 2))[0]]; ia = [i for i in np.where((kind == 0) & (sep < .2))[0]]
        for i in sorted(ic, key=lambda i: sep[i])[:6] + sorted(ia, key=lambda i: sep[i])[:8]:
            print(f"   {'comet' if kind[i] else 'body '} {nm[i]:32s} {sep[i] * 60:6.1f} arcmin  motion {((a2[i] - a1[i] + 180) % 360 - 180) * c * 150:7.2f}, {(d2[i] - d1[i]) * 150:6.2f}  {d[i]:5.1f} au  M or H {H[i]:.1f}")
        out.append(dict(field=f, z=h['z'], x=h['x'], y=h['y'], ra=float(s[2, 0]), dec=float(s[2, 1]), btjd=tr, motion_arcsec_h=[float(v) for v in mv]))
json.dump(out, open(f'/home/user/mlog/{name}_pos.json', 'w'))
