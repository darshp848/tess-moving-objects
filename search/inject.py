"""Inject moving sources into a binned cube BEFORE star subtraction.

Orbits are random (off the search grid), positions sub-pixel, the PRF is the MAST model at the local pixel
phase, motion within a bin is integrated. Flux: Tmag 20.44 = 1 e/s. Writes cube_inj.npy and inj_MODE.json.
"""
import json, sys, shutil, numpy as np
from pathlib import Path
from . import geom, prf
from .load import get_wcs
VT = 0.65   # V - Tmag used in the literature for these objects (Han 2026, Walton)
ZP = 20.44


def run(d, mode='fast', n=400, seed=1, mags=(18.5, 22.5), src='cube.npy', dst='cube_inj.npy', backward=False, delta=None, stamps=None):
    """stamps: first rows of the strips (128 rows) that are needed. No cube is written; returns (objects, {bin: [(x, y, stamp)]})."""
    d = Path(d); meta = json.load(open(d / 'meta.json')); w = get_wcs(meta); cfg = geom.RANGES[mode]; r = np.random.default_rng(seed)
    b = meta['bins']; t = np.array([q['btjd'] for q in b]); ib = [q['bin'] for q in b]; tref = (t[0] + t[-1]) / 2; obs = geom.observer(t)
    out = []
    sub = (np.arange(3) - 1) / 3 * meta['hours'] / 24; ts = (t[:, None] + sub).ravel(); Rs = obs(ts); add = {}
    while len(out) < n:
        x, y = r.uniform(5, 2042, 2); T = geom.Tile(w, x, y, t, obs, tref); dl = np.exp(r.uniform(*np.log(delta or cfg['delta']))); rh = np.linalg.norm(T.R0 + dl * T.n)
        vm = np.sqrt(1.6 * geom.GM / rh); s = vm * np.sqrt(r.uniform()); a = r.uniform(0, 2 * np.pi); va, vb = s * np.cos(a), s * np.sin(a)
        if ((va * T.e + vb * T.q) @ T.east <= 0) != backward: continue
        vr = r.normal(0, .25 * vm); P = T.path(dl, va, vb, ts, vr=vr, R=Rs) + [x, y]; v = geom.linear(ts, P, tref); sp = float(np.hypot(*v))
        if not geom.REPORT[mode][0] <= sp <= geom.REPORT[mode][1]: continue
        V = r.uniform(*mags); fl = 10 ** (-.4 * (V - VT - ZP)); A = prf.model(meta['sector'], meta['cam'], meta['ccd'], x, y); on = 0
        X = P.reshape(len(t), 3, 2); c = np.rint(X[:, 1]).astype(int); K = np.zeros((len(t), 11, 11))
        q = slice(None) if stamps is None else np.where((c[:, 0] >= 5) & (c[:, 0] < 2043) & np.any([(c[:, 1] > y0 - 11) & (c[:, 1] < y0 + 139) for y0 in stamps], 0))[0]
        if stamps is None or len(q):
            for k in range(3): K[q] += prf.stamp(A, X[q, k, 0] - c[q, 0], X[q, k, 1] - c[q, 1]) / 3
        for i in range(len(t)):
            cx, cy = c[i]
            if not (5 <= cx < 2043 and 5 <= cy < 2043): continue
            on += 1
            if stamps is None or K[i].any(): add.setdefault(ib[i], []).append((cx, cy, (fl * K[i]).astype('f4')))
        out.append(dict(x=x, y=y, va=float(va), vb=float(vb), vr=float(vr), vx=float(v[0]), vy=float(v[1]), rate=sp, delta=dl, r=float(rh), V=V, frac=on / len(t), **({} if stamps else dict(lat=T.lat))))
    if stamps is not None: json.dump(out, open(d / f'inj_{mode}.json', 'w')); return out, add
    shutil.copyfile(d / src, d / dst); C = np.lib.format.open_memmap(d / dst, mode='r+')
    for i, L in add.items():
        z = np.array(C[i], 'f4')
        for cx, cy, k in L: z[cy - 5:cy + 6, cx - 5:cx + 6] += k
        C[i] = z
    C.flush(); json.dump(out, open(d / f'inj_{mode}.json', 'w')); return out


def match(inj, peaks, mode, thr, tol_x=3., tol_v=.35, need=None):
    """Blind recovery: any detection over thr, in any tile, at the injected place and speed."""
    H = [h for v in peaks.values() for h in v['hits'] if h['z'] >= thr and (need is None or need(h, v))]
    P = np.array([[h['x'], h['y'], h['vx'], h['vy'], h['z']] for h in H]).reshape(-1, 5); res = []
    for o in inj:
        dx = np.hypot(P[:, 0] - o['x'], P[:, 1] - o['y']); dv = np.hypot(P[:, 2] - o['vx'], P[:, 3] - o['vy'])
        k = (dx < tol_x) & (dv < tol_v); res.append(float(P[k, 4].max()) if k.any() else 0.)
    return np.array(res)


if __name__ == '__main__': run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
