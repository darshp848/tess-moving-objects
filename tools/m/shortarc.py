"""Could an unmatched peak be a catalogued distant object whose orbit is poorly known?  Not a full check (session K).

  cd CODE worktree; python shortarc.py sSSSS_C_D [zmin] [max days along the orbit]

A distant object seen for only days or months has a good orbit plane and a bad place along it. For every body beyond 5 au seen on one
opposition only, the body is moved along its own two-body orbit by up to MAXDT days, and the smallest distance to the peak is
printed when it is under 10 arcmin with a speed and direction near those of the peak. dt says how far it had to be moved.
The last line of a peak gives how many such matches the same peak has at eight shifted places (2 and 4 deg east and west, and
north and south): the chance level.
"""
import gzip, json, sys, numpy as np
sys.path.insert(0, '.')
from search import geom, load, known
name = sys.argv[1]; zmin = float(sys.argv[2]) if len(sys.argv) > 2 else 7.5; MAXDT = float(sys.argv[3]) if len(sys.argv) > 3 else 900; sec = int(name[1:5]); GM = known.GMS
meta = json.load(open(f'data/small/{name}/meta.json')); w = load.get_wcs(meta); obs = geom.observer(np.array([b['btjd'] for b in meta['bins']]))
S = np.asarray(known.states(sec)); z = np.load(known.CACHE / 'orbits.npz'); T0 = known.mids()[sec]; O = known.tess(sec); sun = np.concatenate([k.ravel() for k in known.sun_state(T0)])
P = S[:3] - sun[:3, None]; V = S[3:] - sun[3:6, None]; r = np.linalg.norm(P, axis=0); a = 1 / (2 / r - (V ** 2).sum(0) / GM); far = np.where((r > 5) & (a > 5) & (z['kind'] != 1))[0]
arc = {}
for L in gzip.open(known.CACHE / 'MPCORB.DAT.gz', 'rt', errors='replace'):
    if len(L) > 195 and L[92:103].strip().replace('.', '').isdigit() and float(L[92:103]) > 5 and L[123:126].strip() in ('1', ''): arc[L[166:194].strip()] = L[127:136].strip()
nm = z['name'][far]; k = np.array([str(n) in arc for n in nm]); far = far[k]; nm = nm[k]; P, V, a, r, H, G = P[:, far], V[:, far], a[far], r[far], z['H'][far], z['G'][far]
n = np.sqrt(GM / a ** 3); h = np.cross(P.T, V.T).T; ev = np.cross(V.T, h.T).T / GM - P / r; e = np.linalg.norm(ev, axis=0); A = ev / e; B = np.cross(h.T, A.T).T; B /= np.linalg.norm(B, axis=0)
E0 = np.arctan2((P * V).sum(0) / np.sqrt(GM * a), 1 - r / a); M0 = E0 - e * np.sin(E0)


def at(dt):                                   # heliocentric place and speed, each body moved dt days along its orbit
    M = M0 + n * dt; E = M + e * np.sin(M)
    for _ in range(25): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    c, s = np.cos(E), np.sin(E); b = np.sqrt(1 - e ** 2); X = a * ((c - e) * A + b * s * B); return X, a * n / (1 - e * c) * (-s * A + b * c * B)


def seen(X, V, t):                            # from TESS at BTJD t, body state given at the sector's middle
    o = O(t).ravel() - sun[:3]; Y = X + V * (t + 2457000 - T0); d = np.linalg.norm(Y - o[:, None], axis=0); U = Y - V * d / known.CLIGHT - o[:, None]; ra, de = known.unit2sky(U / np.linalg.norm(U, axis=0)); return ra, de, d


print(f'{name}: {len(far)} one-opposition bodies beyond 5 au'); GR = np.arange(-MAXDT, MAXDT + 1, 10.); ST = {}
for m, f in (('fast', name), ('slow', name + '_slow')):
    R = json.load(open(f'results/part-b/{f}.json'))
    for q in R['peaks']['fwd']:
        if not q['good'] or q['z'] < zmin or q.get('known'): continue
        x, y = [int(np.clip(q[k], 0, 2047)) // 256 * 256 + 128 for k in 'xy']; tr = R['tref']; T = geom.Tile(w, x, y, np.array([tr - .5, tr + .5, tr]), obs, tr)
        s = w.all_pix2world(T.path(q['delta'], q['va'], q['vb']) + [q['x'], q['y']], 0); c = np.cos(np.radians(s[2, 1])); mv = np.array([(s[1, 0] - s[0, 0]) * c, s[1, 1] - s[0, 1]]) * 3600
        if not ST:
            for g in GR: X, W = at(g); p = seen(X, W, tr); p1 = seen(X, W, tr - .5); p2 = seen(X, W, tr + .5); ST[g] = p[0], p[1], ((p2[0] - p1[0] + 180) % 360 - 180) * np.cos(np.radians(p[1])) * 3600, (p2[1] - p1[1]) * 3600, p[2], np.linalg.norm(X, axis=0)
        def match(ra, de):
            best = {}
            for g, (A1, D1, m1, m2, dd, rr) in ST.items():
                sx = ((A1 - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 60; sy = (D1 - de) * 60; sep = np.hypot(sx, sy); ok = np.where((sep < 25) & (np.hypot(m1 - mv[0], m2 - mv[1]) < max(8, .1 * np.hypot(*mv))))[0]
                for i in ok:                  # distance of the peak from the body's path, within half a grid step
                    u = np.array([m1[i], m2[i]]) / np.hypot(m1[i], m2[i]); al = sx[i] * u[0] + sy[i] * u[1]; cr = abs(sx[i] * u[1] - sy[i] * u[0])
                    if abs(al) < 20 and cr < 10 and (i not in best or cr + abs(al) < best[i][0]): best[i] = (cr + abs(al), cr, g, m1[i], m2[i], dd[i], rr[i])
            return best
        b = match(s[2, 0], s[2, 1]); print(f"\n{f} z {q['z']:.1f} x {q['x']:.1f} y {q['y']:.1f}  motion {mv[0]:.1f} {mv[1]:.1f} arcsec/day, delta {q['delta']:.1f}, V {q.get('vet', {}).get('V', 0):.1f}")
        for i, (_, cr, g, m1, m2, dd, rr) in sorted(b.items(), key=lambda t: abs(t[1][2])): print(f"   {nm[i]:<12} arc {arc[str(nm[i])]:<10} moved {g:+5.0f} d, off its path {cr:4.1f} arcmin, motion {m1:7.1f} {m2:6.1f}, {dd:5.1f} au, V {H[i] + 5 * np.log10(dd * rr):.1f}")
        cnt = [len(match(s[2, 0] + i / c, s[2, 1] + j)) for i, j in ((2, 0), (-2, 0), (4, 0), (-4, 0), (0, 2), (0, -2), (0, 4), (0, -4))]; print(f'   matches at eight shifted places: {cnt}')
