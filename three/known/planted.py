"""Planted tracklets hidden in the real isolated-tracklet list. planted.py ORBITS.json ITF.npz OUT.npz KEY.json N
N per object: an orbit drawn from the covariance (so also away from the best orbit), a random time from 1990 to 2026 at a random station of the list, 3 positions over 0.4 to 1.5 h, 0.2 arcsec noise."""
import sys, json, numpy as np, core
O = json.load(open(sys.argv[1])); z = np.load(sys.argv[2]); L = {k: z[k] for k in z.files}; rng = np.random.default_rng(44); n0 = len(L['jd']); rows = []; info = {}; codes = [c for c in ('F51', 'F52', '703', 'G96', 'W84', 'V00', '695', '568', 'T09', 'T05', 'T08', '691') if c in core._OBS]; m = 0
for k, o in O.items():
    p, F, o0, V = (np.array(o[x]) for x in ('p', 'F', 'o0', 'cov')); d = np.sqrt(np.diag(V)); w, v = np.linalg.eigh(V / np.outer(d, d)); A = v * np.sqrt(np.maximum(w, 0)) * d[:, None]
    for q in range(int(sys.argv[5])):
        X = core.tostate(p + A @ rng.normal(size=6), F, o0); c = codes[rng.integers(len(codes))]; t = rng.uniform(2447892, 2461390) + np.sort(np.r_[0, rng.uniform(.4, 1.5) / 24 * np.array([.5, 1])]); ob = core.ground(t, c); D = core.look(X, o['epoch'], core.utc2tdb(t), ob, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; de = np.degrees(np.arcsin(D[:, 2])); ra = np.degrees(np.arctan2(D[:, 1], D[:, 0])) % 360; e = rng.normal(0, .2, (3, 2)) / 3600; nm = f'PLT{m:04d}'; info[nm] = dict(object=k, jd=float(t[0]), station=c); m += 1
        rows += [(t[y], ra[y] + e[y, 0] / np.cos(np.radians(de[y])), de[y] + e[y, 1], nm, c) for y in range(3)]
key = np.array([list(('     ' + r[3]).ljust(12).encode()) for r in rows], 'u1'); stn = np.array([list(r[4].encode()) for r in rows], 'u1'); N = len(rows)
L['jd'] = np.r_[L['jd'], [r[0] for r in rows]]; L['ra'] = np.r_[L['ra'], [r[1] for r in rows]]; L['dec'] = np.r_[L['dec'], [r[2] for r in rows]]; L['mag'] = np.r_[L['mag'], np.full(N, 22, 'f4')]; L['key'] = np.r_[L['key'], key]; L['stn'] = np.r_[L['stn'], stn]; L['sat'] = np.r_[L['sat'], np.full((N, 3), np.nan, 'f4')]; L['s'] = np.r_[L['s'], n0 + np.arange(0, N, 3)]; L['n'] = np.r_[L['n'], np.full(N // 3, 3)]
np.savez(sys.argv[3], **L); json.dump(info, open(sys.argv[4], 'w')); print('planted', m)
