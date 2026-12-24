"""Does a track move like a planet? Stray light and ghosts of a bright planet (also one outside the field) copy the planet's path,
scaled and maybe mirrored, with the wiggle that TESS's own orbit gives it. A real object at another distance does not.

  planet.py RESULT.json [zmin]          run in the CODE worktree. Uses forward peaks that pass the cuts.

For each planet within 60 deg: a similarity fit (scale, turn, shift; also mirrored) of the planet's track to the source's track in the tangent
plane, over the time the source is on the CCD. Printed: scale, turn, rms of the fit in px, and the rms that a straight line at constant speed leaves
(if the line is as good, the curve says nothing), and the speed ratio range. The planet is suspected if the fit is far better than the line, the
scale is near 1 or -1, and the turn is near 0, 180 or a mirror. It is a warning, not a proof: distances close to the planet's own look alike.
"""
import json, sys, numpy as np
sys.path.insert(0, '.')
from search import geom, load, known
from astropy.io import fits
f = sys.argv[1]; zmin = float(sys.argv[2]) if len(sys.argv) > 2 else 7.5; r = json.load(open(f)); sec, cam, ccd = r['sector'], r['cam'], r['ccd']
w = known.wcs_of(known.field(sec, cam, ccd)); T0 = known.mids()[sec] - 2457000; O = known.tess(sec); PL = dict(Venus=2, Mars=4, Jupiter=5, Saturn=6, Uranus=7, Neptune=8)


def planet(i, t):
    V = []
    for q in t:
        jd = q + 2457000; o = O(q).ravel(); p = known.eph()[0, i].compute(jd) / known.AU; d = np.linalg.norm(p - o); V.append(known.eph()[0, i].compute(jd - d / known.CLIGHT) / known.AU - o)
    return np.array(V).T


def plane(U, c):          # tangent plane at c, in units of 21 arcsec
    e = np.cross([0, 0, 1], c); e /= np.linalg.norm(e); n = np.cross(c, e); k = U.T @ c; return np.array([U.T @ e / k, U.T @ n / k]) * 206265 / 21


def dirplane(V): U = V / np.linalg.norm(V, axis=0); c = U.mean(1); return plane(U, c / np.linalg.norm(c))
for h in r['peaks']['fwd']:
    if not h['good'] or h['z'] < zmin: continue
    x, y = [int(np.clip(h[k], 0, 2047)) // 256 * 256 + 128 for k in 'xy']; seg = [k for k, s in enumerate(h['segd']) if s > 0]
    a, b = r['tref'] - 13, r['tref'] + 13; a, b = max(a, a + 26 * seg[0] / 8), min(b, a + 26 * (seg[-1] + 1) / 8); t = np.linspace(a, b, 25); T = geom.Tile(w, x, y, t, geom.observer(np.r_[a - .1, t, b + .1]), r['tref'])
    s = w.all_pix2world(T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']], 0); U = known.sky2unit(s[:, 0], s[:, 1]); Q = dirplane(U); q = Q[0] + 1j * Q[1]; q = q - q.mean(); tt = t - t.mean()
    line = abs(q - tt * (q * tt).sum() / (tt * tt).sum()); print(f"\nS{sec} {cam}-{ccd} {r['mode']} z {h['z']:.1f} ({h['x']:.0f}, {h['y']:.0f}) delta {h['delta']:.1f} known {[k['name'] for k in h.get('known', [])]}  straight-line rms {np.sqrt((line**2).mean()):.2f} px")
    for nm, i in PL.items():
        V = planet(i, t); d = np.linalg.norm(V, axis=0); sep = np.degrees(np.arccos(np.clip((V / d * U).sum(0), -1, 1))).mean()
        if sep > 60: continue
        p = dirplane(V); p = p[0] + 1j * p[1]; p = p - p.mean(); v = abs(np.diff(q)) / abs(np.diff(p)); res = []
        for mir, g in (('direct', p), ('mirror', p.conj())):
            k = (q * g.conj()).sum() / (abs(g) ** 2).sum(); res.append((np.sqrt((abs(q - k * g) ** 2).mean()), mir, abs(k), np.degrees(np.angle(k))))
        e, mir, k, an = min(res); print(f'   {nm:8s} {sep:5.1f} deg away at {d.mean():5.2f} au: best {mir} scale {k:.3f} turn {an:6.1f} deg, rms {e:.2f} px; speed ratio {v.min():.2f} to {v.max():.2f}')
