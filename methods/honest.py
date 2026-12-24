"""Injections the search was not built for, on one cube. python -m methods.honest make DIR | flux DIR"""
import search, json, sys, shutil, numpy as np
from pathlib import Path
from search import geom, clean, inject
from search.load import get_wcs
from methods.bench import only


def orbit(r, T, kind):
    """One orbit at the tile centre. base: as search.inject. retro: heliocentric motion to the west. radial: |radial speed| 0.6-1
    of the escape speed, bound. near: 2.5-4.4 au from TESS. All bound."""
    dl = np.exp(r.uniform(*np.log((2.5, 4.4) if kind == 'near' else (4.5, 32.)))); rh = np.linalg.norm(T.R0 + dl * T.n); ve = np.sqrt(2 * geom.GM / rh); vm = np.sqrt(1.6 * geom.GM / rh)
    if kind == 'radial': vr = r.choice([-1, 1]) * r.uniform(.6, 1) * ve; s = np.sqrt(ve**2 - vr**2) * np.sqrt(r.uniform())
    else: vr = r.normal(0, .25 * vm); s = vm * np.sqrt(r.uniform())
    a = r.uniform(0, 2 * np.pi); va, vb = s * np.cos(a), s * np.sin(a); e = (va * T.e + vb * T.q) @ T.east
    if (e > 0) == (kind == 'retro') or vr**2 + s**2 > ve**2: return None
    return dl, va, vb, vr, rh


def draw(d, counts, mags, seed):
    meta = json.load(open(d / 'meta.json')); w = get_wcs(meta); t = np.array([q['btjd'] for q in meta['bins']]); tref = (t[0] + t[-1]) / 2; obs = geom.observer(t); r = np.random.default_rng(seed); out = []
    for kind, n in counts.items():
        k = tries = 0
        while k < n:
            tries += 1; x, y = r.uniform(60, 1988, 2); T = geom.Tile(w, x, y, t, obs, tref) if tries % 20 == 1 else T; q = orbit(r, T, kind)
            if tries % 20 == 1: X, Y = x, y
            if q is None: continue
            dl, va, vb, vr, rh = q; P = T.path(dl, va, vb, vr=vr) + [X, Y]; v = geom.linear(t, P, tref); sp = np.hypot(*v)
            if not 6 <= sp <= 18: continue
            out.append(dict(kind=kind, x=X, y=Y, va=float(va), vb=float(vb), vr=float(vr), vx=float(v[0]), vy=float(v[1]), rate=float(sp), delta=float(dl), r=float(rh), V=float(r.uniform(*mags)), frac=float(np.mean((P > 5).all(1) & (P < 2042).all(1)))))
            k += 1; tries = 0
    return out


if __name__ == '__main__':
    d = Path(sys.argv[2]); L = draw(d, dict(base=200, retro=150, radial=150, near=100), (20.5, 21.5), 31)
    for k in ('base', 'retro', 'radial', 'near'): q = [o for o in L if o['kind'] == k]; print(k, len(q), 'median rate %.1f, distance %.1f au' % (np.median([o['rate'] for o in q]), np.median([o['delta'] for o in q])))
    shutil.copyfile(d / 'cube.npy', d / 'cube_h.npy'); only(d, L, 'cube_h.npy'); json.dump(L, open(d / 'inj_h.json', 'w')); clean.run(d, 'fast', 'cube_h.npy', 4, '_h'); (d / 'cube_h.npy').unlink()
