"""Scene model of Gaia stars as a cleaning step before the shift-and-add, and its test on strips.

Idea and magnitude formula Tm(): macrogrants/skydex, findings/followups/tic-209451163-duotransit/code/
full-frame-dips-and-periods/tesspix.py. MIT License, Copyright (c) 2026 skydex contributors, see tools/THIRD-PARTY.md.
Written anew for full chips: that program fits one star in a 15 px cutout.

For each block (128 columns, 136 rows) and each time bin, bin minus median image is fitted by a linear sum of images:
  g1  Gaia scene, its x and y derivatives (pointing), constant, plane
  g2  g1 and the second derivatives (focus, width)
  m1, m2  the same made from the median image of the block, without Gaia
  gm  g2 and m1 together
  p   constant and plane alone (control, added 22:10 UTC after the first numbers of Sector 23)
and the fit is taken off (weighted, two rounds with clipping). Then search/clean.py goes on with splines and npc components.
drop:Q leaves out the fraction Q of the bins with the brightest background (chip median); dropmax:Q uses the brightest cell.

Run from a checkout that has search/ and methods/ of branch `speed`:
  python scene.py strips DIR GAIACSVS       planted objects (V 21.0, seed 21) in strips; scene images
  python scene.py test DIR OUT.json name=npc:16,t:g2 ...      the first name is the reference
"""
import sys, os
sys.path.insert(0, os.getcwd())
import search, csv, glob, json, pickle, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from search import clean, fast, geom, inject, known, load, prf, stack
from search.clib import direct, crms
ROWS = tuple(int(v) for v in os.environ.get('ROWS', '256,1024,1664').split(',')); EDGE = [6, 8, 10, 14, 18.1]; BLK = 128; SAT = 25000.
NAMES = ('S', 'Sx', 'Sy', 'Sxx', 'Syy', 'Sxy')


def Tm(g, x):
    x = np.where(np.isfinite(x), x, 1.2); return g - .00522555 * x**3 + .0891337 * x**2 - .633923 * x + .0324473


def stars(meta, files):
    """Pixel places at mid-sector and TESS flux (e/s) of the Gaia stars."""
    A = {}
    for f in files:
        for r in csv.DictReader(open(f)): A[r['ra'], r['dec']] = [float(r[k]) if r[k] not in ('', 'null') else np.nan for k in ('ra', 'dec', 'pmra', 'pmdec', 'phot_g_mean_mag', 'bp_rp')]
    A = np.array(list(A.values())); b = meta['bins']; yr = ((b[0]['btjd'] + b[-1]['btjd']) / 2 + 2457000 - 2457388.5) / 365.25; pm = np.nan_to_num(A[:, 2:4])
    x, y = known.sky2pix(load.get_wcs(meta), A[:, 0] + pm[:, 0] * yr / 3.6e6 / np.cos(np.radians(A[:, 1])), A[:, 1] + pm[:, 1] * yr / 3.6e6)
    k = np.isfinite(x) & (x > -7) & (x < 2055) & (y > -7) & (y < 2055); return x[k], y[k], 10 ** (-.4 * (Tm(A[k, 4], A[k, 5]) - 20.44))


def render(meta, st, ya, yb, dx=0., dy=0., half=6, h=.25):
    """Gaia scene and derivatives for rows ya..yb: (6, rows, 2048)."""
    X, Y, F = st; X = X + dx; Y = Y + dy; k = (Y > ya - half - 1) & (Y < yb + half) ; X, Y, F = X[k], Y[k], F[k]; H = yb - ya; O = np.zeros((6, H + 2 * half + 2, 2048 + 2 * half + 2))
    sh = [(0, 0), (h, 0), (-h, 0), (0, h), (0, -h), (h, h), (-h, -h), (h, -h), (-h, h)]; g = np.arange(-half, half + 1)
    for c in range(0, 2048, BLK):
        k = np.where((X >= c - (8 if c == 0 else 0)) & (X < c + BLK + (8 if c == 2048 - BLK else 0)))[0]; A = prf.model(meta['sector'], meta['cam'], meta['ccd'], c + 64, (ya + yb) / 2)
        for q in np.array_split(k, max(1, len(k) // 2000)):
            if not len(q): continue
            cx, cy = np.rint(X[q]).astype(int), np.rint(Y[q]).astype(int); Z = [prf.stamp(A, X[q] - cx + a, Y[q] - cy + b, half) for a, b in sh]
            D = [Z[0], (Z[1] - Z[2]) / (2 * h), (Z[3] - Z[4]) / (2 * h), (Z[1] + Z[2] - 2 * Z[0]) / h**2, (Z[3] + Z[4] - 2 * Z[0]) / h**2, (Z[5] + Z[6] - Z[7] - Z[8]) / (4 * h * h)]
            iy = (cy - ya + half + 1)[:, None, None] + g[:, None]; ix = (cx + half + 1)[:, None, None] + g; ok = (iy >= 0) & (iy < O.shape[1]) & (ix >= 0) & (ix < O.shape[2]); iy, ix = np.broadcast_arrays(iy, ix)
            for j in range(6): np.add.at(O[j], (iy[ok], ix[ok]), (D[j] * F[q][:, None, None])[ok])
    m = half + 1; return O[:, m:-m, m:-m].astype('f4')


def plane(H, W): y, x = np.mgrid[:H, :W]; return [np.ones((H, W)), (x - W / 2) / W, (y - H / 2) / H]


def scene_strip(a):
    """Scene of one strip, moved to the median image: shift found per strip in two rounds."""
    d, y0, st, C = a; d = Path(d); meta = json.load(open(d / 'meta.json')); ya, yb = max(0, y0 - 4), min(2048, y0 + BLK + 4); idx = [b['bin'] for b in meta['bins']]
    ref = np.load(d / 'ref.npy'); g = load.smooth_bg(ref); M = (ref - load.expand(g))[ya:yb]; C = np.load(d / f'strip_{y0}.npy', mmap_mode='r') if C is None else C; M = (M + np.median(np.asarray(C[idx[::3]], 'f4'), 0)).astype('f4')
    dx = dy = 0.; log = []
    for it in range(3):
        G = render(meta, st, ya, yb, dx, dy); r = []
        for c in range(0, 2048, BLK):
            m = M[:, c:c + BLK]; q = G[:, :, c:c + BLK]; use = m < SAT; B = np.stack([*q, *plane(*m.shape)], -1)[use]; w = 1 / np.sqrt(np.maximum(m[use], 0) + 100 + (.02 * m[use])**2)
            p = np.linalg.lstsq(B * w[:, None], m[use] * w, rcond=None)[0]; e = m[use] - B @ p; r.append((p[0], -p[1] / p[0], -p[2] / p[0], 1 - np.var(e * w) / np.var(m[use] * w)))
        r = np.array(r); log.append(np.round(np.median(r, 0), 3).tolist())
        if it < 2: dx -= np.median(r[:, 1]); dy -= np.median(r[:, 2])          # model at X - s: the sign of the derivative terms is that of a moved star
    np.savez(d / f'scene_{y0}.npz', G=G, M=M); return y0, len(st[0]), [round(dx, 3), round(dy, 3)], log


def templates(kind, G, M):
    """Images for one block, (pixels, K)."""
    T = []
    if kind in ('g1', 'g2', 'gm'): T += list(G[:3] if kind == 'g1' else G)
    if kind in ('m1', 'm2', 'gm'):
        my, mx = np.gradient(M); T += [M, mx, my]
        if kind == 'm2': myy, myx = np.gradient(my); T += [np.gradient(mx)[1], myy, myx]
    T += plane(*M.shape); B = np.stack([t.ravel() for t in T], -1).astype('f8'); return B / np.maximum(np.sqrt((B**2).mean(0)), 1e-9)


def fit_off(X, B, M, nframe=2.):
    """X (T, P) minus the fit of the images B (P, K), pixel weights from photon noise and 0.2% of the star light; two clipped rounds."""
    from scipy.ndimage import binary_dilation
    use = ~binary_dilation(M > SAT, iterations=3).ravel() if (M > SAT).any() else np.ones(M.size, bool); m = M.ravel(); v = 1 / (np.maximum(m, 0) / 1425 / nframe + .3 + (.002 * np.maximum(m, 0))**2); v = np.where(use, v, 0).astype('f4')
    med = np.median(X[::3], 0); Y = X - med; W = (B * v[:, None]); A = np.linalg.pinv(B.T @ W) @ W.T; A = A.astype('f4'); B = B.astype('f4'); R = Y - (Y @ A.T) @ B.T
    for _ in range(2):
        s = np.maximum(crms(R, 1), 1e-3)[:, None] * np.maximum(crms(R / np.maximum(crms(R, 1), 1e-3)[:, None], 0), 1e-3)[None]
        F = Y - R; Z = F + np.clip(R, -3 * s, 3 * s); R = Y - (Z @ A.T) @ B.T
    return R + med


def strip_fn(d, y0, kind):
    """Loader for fast.work: planted strip if there is one, else the rows of the cube; scene taken off block by block."""
    def f(cube, ya, yb):
        s = Path(d) / f'strip_{y0}.npy'; C = np.load(s) if s.exists() and not os.environ.get('NOSTRIP') else np.array(cube[:, ya:yb])
        if kind:
            q = np.load(Path(d) / f'scene_{y0}.npz'); G, M = q['G'], q['M']; idx = np.array([b['bin'] for b in json.load(open(Path(d) / 'meta.json'))['bins']])
            for c in range(0, 2048, BLK): C[idx, :, c:c + BLK] = np.clip(fit_off(C[idx, :, c:c + BLK].astype('f4').reshape(len(idx), -1), templates(kind, G[:, :, c:c + BLK], M[:, c:c + BLK]), M[:, c:c + BLK]).reshape(len(idx), yb - ya, -1), -6e4, 6e4)
        return C
    return f


_fb = fast.block


def block0(X, t, cfg, tn, O):
    """npc 0 is not possible in fast.block: use the older code of clean.py."""
    if cfg['npc']: return _fb(X, t, cfg, tn, O)
    r, sg, s = clean.block(X, t, cfg, tn); O[:] = r; return np.ones(len(X), 'f4'), sg.astype('f4'), s.astype('f4')


def job(a):
    d, y, c, tag, bins, src = a; clean.CFG['fast'].update({k: v for k, v in c.items() if k in ('npc', 'knot')}); fast.block = block0
    fast.work((d, y, 'fast', tag, bins, src), strip=strip_fn(d, y, c.get('t'))); return y


def choose(meta, c):
    b = meta['bins']; keep = np.ones(len(b), bool)
    for k, q in (('drop', 'bg'), ('dropmax', 'bgmax')):
        if c.get(k): v = np.array([e[q] for e in b]); keep &= v < np.quantile(v, 1 - c[k])
    return [np.array([i]) for i in np.where(keep)[0]]


def strips(d, files, plant=True):
    d = Path(d); meta = json.load(open(d / 'meta.json')); t0 = time.time(); prf.raw(meta['sector'], meta['cam'], meta['ccd'])
    if plant:
        L, add = inject.run(d, 'fast', 1500, seed=21, mags=(21., 21.001), stamps=ROWS); json.dump(L, open(d / 'inj_t.json', 'w')); cube = np.load(d / 'cube.npy', mmap_mode='r')
        for y0 in ROWS:
            ya, yb = y0 - 4, y0 + BLK + 4; C = np.array(cube[:, ya:yb]).astype('f4')
            for i, q in add.items():

                for cx, cy, k in q:
                    a, b = max(cy - 5, ya), min(cy + 6, yb)
                    if a < b: C[i, a - ya:b - ya, cx - 5:cx + 6] += k[a - cy + 5:b - cy + 5]
            np.save(d / f'strip_{y0}.npy', C.astype('f2')); del C
        print('planted', len(L), f'{time.time()-t0:.0f}s', flush=True)
    st = stars(meta, files); print('Gaia stars on chip', len(st[0]), flush=True); cube = None
    with ProcessPoolExecutor(3) as p:
        for r in p.map(scene_strip, [(str(d), y, st, None) for y in ROWS]): print('scene row, stars, shift, [scale, dx, dy, share of variance explained]', *r, f'{time.time()-t0:.0f}s', flush=True)


def zval(F, Q, ok):
    """Q (n, T, 2), ok (n, T): S/N along paths, weights."""
    Q = Q.copy(); Q[~ok] = -99; a, w = direct(F.N, F.D, Q[..., 0], Q[..., 1], F.g, 8, clean.UN, clean.UD); return a.sum(1) / np.sqrt(np.maximum(w.sum(1), 1)), w.sum(1)


KEDGE = [0, 25, 1e9]; NC = 300     # 40 moved copies as in clean2.py gave a noise unit good to 2% only


def score(d, bins, seed=3):
    """Raw S/N on the true track and on NC moved copies of it, for planted objects (P) and known objects (K): {key: (rate, z, noise list, facts)}."""
    from scipy.interpolate import CubicSpline
    d = Path(d); m = json.load(open(d / 'meta.json')); ta = np.array([e['btjd'] for e in m['bins']]); tr = (ta[0] + ta[-1]) / 2; sel = np.array([g[0] for g in bins]); F = stack.Field(d, 'fast', '_t'); r = np.random.default_rng(seed); P, K = {}, {}
    def one(q, i, y0):
        s = np.c_[np.r_[0, r.uniform(-300, 300, NC)], np.r_[0, r.uniform(y0 + 2, y0 + 125, NC) - q[i, 1].mean()]]; z, w = zval(F, np.where(i[None, :, None], q[None] + s[:, None], -99.)[:, sel], np.broadcast_to(i[sel], (NC + 1, len(sel))))
        return z, w, z[1:][w[1:] > .5 * np.median(w[1:])]          # a moved copy that leaves the chip or lies on masked pixels for half its time does not count
    for j, o in enumerate(json.load(open(d / 'inj_t.json'))):
        T = None
        for y0 in ROWS:
            if abs(o['y'] - y0 - 64) > 400: continue
            if T is None: T = geom.Tile(F.w, o['x'], o['y'], ta, F.obs, tr); q = T.path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']]
            i = (q[:, 1] > y0 + 1) & (q[:, 1] < y0 + 126) & (q[:, 0] > 1) & (q[:, 0] < 2045)
            if i.mean() < .4: continue
            z, w, n = one(q, i, y0)
            if w[0] > 20 * i.sum() / 400: P[j, y0] = (o['rate'], z[0], n, dict(f=float(i.mean())))
    # known objects with a track on file: V 17.5 to 20.5 and up to 60 px/day, or r over 4.5 au to V 22.5; those masked by clean.py are left out
    f = Path(os.environ.get('TRACKS', known.OUT)) / f"s{m['sector']:04}_c{m['cam']}_ccd{m['ccd']}.json"
    for o in json.loads(f.read_text()):
        if len(o.get('track', ())) < 4 or not (17.5 <= o['V'] <= 20.5 or (o['r_au'] > 4.5 and o['V'] < 22.5)) or (o['V'] < 19 and o['rate_px_day'] > 20) or o['rate_px_day'] > 60: continue
        a = np.array(o['track']); a = a[np.r_[True, np.diff(a[:, 0]) > 0]]; q = CubicSpline(a[:, 0], a[:, 1:])(ta); on = (ta >= a[0, 0]) & (ta <= a[-1, 0])
        for y0 in ROWS:
            i = on & (q[:, 1] > y0 + 1) & (q[:, 1] < y0 + 126) & (q[:, 0] > 1) & (q[:, 0] < 2045)
            if i.sum() < 24: continue
            z, w, n = one(q, i, y0); K[o['name'], y0] = (o['rate_px_day'], z[0], n, dict(V=o['V'], r=o['r_au'], hours=int(i.sum())))
    return P, K


def units(A, keys, edge):
    """Median and spread of the moved tracks per speed class; returns the S/N of the keys in that unit."""
    rt = np.array([A[k][0] for k in keys]); z = np.array([A[k][1] for k in keys]); U = []; ns = []
    for p, q in zip(edge, edge[1:]):
        h = np.where((rt >= p) & (rt < q))[0]
        if not len(h): continue
        n = np.concatenate([A[keys[i]][2] for i in h]); m = np.median(n); sd = np.diff(np.percentile(n, [15.87, 84.13]))[0] / 2; z[h] = (z[h] - m) / sd; U.append(round(float(sd), 3)); ns.append((n - m) / sd)
    return z, U, np.concatenate(ns)


def compare(A, B, edge, zmin=None, nb=200):
    """Ratio of the median S/N, A over B; error from drawing the objects again, with their noise tracks, 200 times."""
    k = [q for q in A if q in B]; zb = units(B, k, edge)[0]; r = np.random.default_rng(1); cls = np.digitize([B[q][0] for q in k], edge)
    use = np.ones(len(k), bool) if zmin is None else zb > zmin
    def st(i):
        q = [k[j] for j in i]; a, b = units(A, q, edge)[0], units(B, q, edge)[0]; u = use[i]; a, b, c = a[u], b[u], cls[i][u]
        return np.array([np.median(a) / np.median(b), np.median(a / b), *[np.median(a[c == e]) / np.median(b[c == e]) if (c == e).any() else np.nan for e in range(1, len(edge))]])
    v = st(np.arange(len(k))); e = np.nanstd([st(r.integers(len(k), size=len(k))) for _ in range(nb)], 0); return v, e, int(use.sum()), k, zb


def test(d, out, confs):
    d = Path(d); out = Path(out); meta = json.load(open(d / 'meta.json')); key = f"{d.name}|{','.join(map(str, ROWS))}"; pk = d / 'keep.pkl'; keep = pickle.load(open(pk, 'rb')) if pk.exists() else {}; first = confs[0][0]
    for name, c in confs:
        if (key, name) in keep: continue
        t0 = time.time(); bins = choose(meta, c)
        for q in 'ND': np.lib.format.open_memmap(d / f'{q}_fast_t.npy', mode='w+', dtype='i1', shape=(len(bins), 2048, 2048))
        np.lib.format.open_memmap(d / 'norm_fast_t.npy', mode='w+', dtype='f4', shape=(32, 32)); json.dump([meta['bins'][g[0]]['btjd'] for g in bins], open(d / 't_fast.json', 'w'))
        with ProcessPoolExecutor(int(os.environ.get('NP', 3))) as p: list(p.map(job, [(str(d), y, c, '_t', bins, 'cube.npy') for y in ROWS]))
        tc = time.time() - t0; t1 = time.time(); keep[key, name] = P, K = score(d, bins); pickle.dump(keep, open(str(pk) + '.t', 'wb')); os.replace(str(pk) + '.t', pk); P0, K0 = keep[key, first]
        z, U, n = units(P, list(P), EDGE); v, e, m, _, _ = compare(P, P0, EDGE); kv, ke, km, kk, kb = compare(K, K0, KEDGE, 5.); ka = units(K, kk, KEDGE)[0]; R = lambda a: [round(float(x), 3) for x in a]
        full = json.load(open(out)) if out.exists() else {}
        full.setdefault(key, {})[name] = dict(conf=c, bins=len(bins), planted=m, median_sn=round(float(np.median(z)), 2), ratio=R(v[:1])[0], err=R(e[:1])[0], pair_ratio=R(v[1:2])[0], pair_err=R(e[1:2])[0], by_rate=R(v[2:]), by_rate_err=R(e[2:]), noise_unit=U, over4_e4=round((n > 4).mean() * 1e4, 1), under4_e4=round((n < -4).mean() * 1e4, 1), abs3_e3=round((abs(n) > 3).mean() * 1e3, 1), clean_s=round(tc), score_s=round(time.time() - t1),
            known_n=km, known_pair_ratio=R(kv[1:2])[0], known_err=R(ke[1:2])[0], known_distant={f'{a} r {K[a, y][3]["r"]:.0f} V {K[a, y][3]["V"]} rows {y}': [round(float(p), 1), round(float(q), 1)] for (a, y), p, q in zip(kk, kb, ka) if K[a, y][3]['r'] > 4.5})
        json.dump(full, open(out, 'w'), indent=1, default=float)
        print(f"{d.name} {name:10s} n {m} S/N {np.median(z):.2f} ratio {v[0]:.3f}+-{e[0]:.3f} pairs {v[1]:.3f}+-{e[1]:.3f} by rate {' '.join(f'{x:.3f}' for x in v[2:])} | noise {U} >4 {(n>4).mean()*1e4:.1f} <-4 {(n<-4).mean()*1e4:.1f} e-4, >3 {(abs(n)>3).mean()*1e3:.1f}e-3 | known {km}: {kv[1]:.3f}+-{ke[1]:.3f} | {tc:.0f}s", flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'strips': strips(sys.argv[2], sys.argv[3:])
    else:
        C = []
        for a in sys.argv[4:]:
            n, _, r = a.partition('='); C.append((n, {k: (v if k == 't' else int(v) if k == 'npc' else float(v)) for k, v in (z.split(':') for z in r.split(',') if z)}))
        test(sys.argv[2], sys.argv[3], C)
