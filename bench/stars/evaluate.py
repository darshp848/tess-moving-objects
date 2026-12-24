"""One evaluation for all methods. evaluate.py OURS_ROOT FIELD_DIR RUN_DIR OUT.json METHOD [METHOD ...]   (first method = ours; RUN_DIR/METHOD_fakes and _nofakes)"""
import os, sys, json, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, sys.argv[1])
import data
from common import *
from search import prf
NR, SEED = 400, 7


def mosaic(d, blocks, F, Y0, X0, H, W, flux=True):
    """Common weights per block, then the filter with the block's PRF kernel. Returns N, D, flux map (unweighted filter), residual."""
    T = len(F.t3); n = np.zeros((T, H, W), 'f4'); v = n.copy(); X = n.copy()
    for y, x in blocks:
        s = np.s_[:, y - Y0:y - Y0 + BLK, x - X0:x - X0 + BLK]; n[s], v[s], X[s] = weights(np.load(d / f'r_{y:04}_{x:04}.npy'))
    N = np.zeros_like(n); D = np.zeros_like(n); A = np.zeros_like(n) if flux else None
    for y, x in blocks:
        K = prf.kernel(prf.model(F.sec, F.cam, F.ccd, x + BLK / 2, y + BLK / 2), 3).astype('f4'); a, b = y - Y0, x - X0; p = [max(a - 3, 0), min(a + BLK + 3, H), max(b - 3, 0), min(b + BLK + 3, W)]; q = np.s_[:, p[0]:p[1], p[2]:p[3]]; i = np.s_[:, a - p[0]:a - p[0] + BLK, b - p[2]:b - p[2] + BLK]; s = np.s_[:, a:a + BLK, b:b + BLK]
        nn, vv = fcorr(n[q], K)[i], fcorr(v[q], K * K)[i]
        if flux: A[s] = fcorr(X[q], K)[i] / (K * K).sum()
        bad = (np.abs(nn[:, ::2, ::2]) > 4 * np.sqrt(np.maximum(vv[:, ::2, ::2], 1e-9))).mean((1, 2)); bad = bad > max(.01, 3 * np.median(bad) + .005)      # rule for bad bins as in clean.py
        if bad.mean() > .25 or os.environ.get('WEIGHTS') == 'plain': bad[:] = False
        nn[bad] = 0; vv[bad] = 0; N[s], D[s] = nn, vv
    return N, D, A, X


def track(P, t):
    """x, y at times t from a list [btjd, x, y]; straight continuation past the ends."""
    P = np.array(P, float); o = []
    for k in (1, 2):
        v = np.interp(t, P[:, 0], P[:, k]); a, b = t < P[0, 0], t > P[-1, 0]; m = min(5, len(P) - 1)
        v[a] = P[0, k] + (t[a] - P[0, 0]) * (P[m, k] - P[0, k]) / (P[m, 0] - P[0, 0]); v[b] = P[-1, k] + (t[b] - P[-1, 0]) * (P[-1, k] - P[-1 - m, k]) / (P[-1, 0] - P[-1 - m, 0]); o.append(v)
    return np.array(o)


def light(F, P):
    """True PRF light of unit flux in every 3 h bin: centre pixels and 11 x 11 stamps (three points per 1 h bin)."""
    x, y = track(P, F.t); m = prf.model(F.sec, F.cam, F.ccd, *[np.median(q) for q in (x, y)]); sub = (np.arange(3) - 1) / 3 / 24; c = np.zeros((len(F.t3), 2), int); K = np.zeros((len(F.t3), 11, 11))
    for k, g in enumerate(F.g3):
        X, Y = track(P, (F.t[g][:, None] + sub).ravel()); c[k] = round(X.mean()), round(Y.mean()); K[k] = prf.stamp(m, X - c[k, 0], Y - c[k, 1]).mean(0)
    return c, K


def snr(N, D, x, y, off):
    """S/N along the track (first row) and along the same track moved by `off`."""
    q = np.r_[[[0, 0]], off]; X, Y = x[None] + q[:, :1], y[None] + q[:, 1:]; n, d = sample(N, X, Y), sample(D, X, Y); w = d.sum(1); return n.sum(1) / np.sqrt(np.maximum(w, 1e-9)), w


def boot(a, b, n=10000, seed=1):
    r = np.random.default_rng(seed); i = r.integers(0, len(a), (n, len(a))); q = np.median(b[i], 1) / np.median(a[i], 1); return [round(float(v), 4) for v in (np.median(b) / np.median(a), *np.percentile(q, [2.5, 97.5]))]


if __name__ == '__main__':
    fd, rd, out, *M = sys.argv[2:]; F = data.Field(fd); rd = Path(rd); blocks = np.array(open(rd / 'blocks.txt').read().split(), int).reshape(-1, 2)
    if (rd / 'only.txt').exists(): blocks = np.array(open(rd / 'only.txt').read().split(), int).reshape(-1, 2)
    Y0, X0 = blocks.min(0); H, W = blocks.max(0) + BLK - [Y0, X0]; O = []
    for q in json.load(open(F.d / 'fakes.json'))['fakes']: O.append(dict(kind='fake', name=q['id'], V=q['V'], flux=q['flux'], P=q['path'], rate=q['rate']))
    for q in json.load(open(F.d / 'known.json'))['objects']: O.append(dict(kind='known', name=q['name'], V=q['V'], P=q['track'], rate=q['rate_px_day']))
    use = []
    for q in O:
        x, y = track(q['P'], F.t3); q['x'], q['y'] = x - X0, y - Y0; q['on'] = float(((q['x'] > 2) & (q['x'] < W - 3) & (q['y'] > 2) & (q['y'] < H - 3)).mean())
        if q['on'] >= .5: use.append(q)
    r = np.random.default_rng(SEED)
    for q in use:      # the same random places for every method; at least 20 px away from the true track, at least 60% as much time in the region
        off = []
        while len(off) < NR:
            o = np.r_[r.uniform(-W, W), r.uniform(-H, H)]; x, y = q['x'] + o[0], q['y'] + o[1]
            if np.hypot(*o) > 20 and ((x > 2) & (x < W - 3) & (y > 2) & (y < H - 3)).mean() >= .6 * q['on']: off.append(o)
        q['off'] = np.array(off)
        if q['kind'] == 'fake': q['c'], q['K'] = light(F, q['P'])
    res = dict(field=F.d.name, region=dict(y0=int(Y0), x0=int(X0), ny=int(H), nx=int(W), blocks=len(blocks)), n_fakes=sum(q['kind'] == 'fake' for q in use), methods={}, objects=[dict(kind=q['kind'], name=q['name'], V=q['V'], rate=round(q['rate'], 2), on=round(q['on'], 2)) for q in use])
    nat = Path(sys.argv[1]) / 'data' / F.d.name       # check: the weights and filter as our search really uses them
    if 'fresh' not in str(F.d) and (nat / 'N_slow_inj.npy').exists() and len(np.load(nat / 'N_slow_inj.npy', mmap_mode='r')) == len(F.t3):
        g = np.s_[:, Y0:Y0 + H, X0:X0 + W]; N, D = np.load(nat / 'N_slow_inj.npy', mmap_mode='r')[g] / 10., np.load(nat / 'D_slow_inj.npy', mmap_mode='r')[g] / 24.; z = []
        for q in use: a, w = snr(N, D, q['x'], q['y'], q['off']); z.append(a[0] / mad(a[1:][w[1:] > .1 * np.median(w[1:])], 0))
        z = np.array(z); fk = np.array([q['kind'] == 'fake' for q in use]); V = np.array([q['V'] for q in use]); res['ours_native_weights'] = dict(sn_median=round(float(np.median(z[fk])), 3), sn_by_V={str(v): round(float(np.median(z[fk & (V == v)])), 3) for v in np.unique(V[fk])}, known={use[i]['name']: round(float(z[i]), 3) for i in np.where(~fk)[0]}, sn=[round(float(v), 3) for v in z]); print('ours, native weights', res['ours_native_weights']['sn_median'], res['ours_native_weights']['sn_by_V'], res['ours_native_weights']['known'], flush=True)
    for m in M:
        N0, D0, A0, R0 = mosaic(rd / f'{m}_nofakes', blocks, F, Y0, X0, H, W); good = D0.sum((1, 2)) > 0; px = mad(A0[:, 1::3, 1::3], 0); nall = mad(A0[good][:, ::2, ::2].ravel(), 0); del A0; zz = [snr(N0, D0, q['x'], q['y'], q['off'][:1])[0][0] for q in use]; del N0, D0
        N, D, _, R = mosaic(rd / f'{m}_fakes', blocks, F, Y0, X0, H, W, False); Z = []; S = []
        for q, z0 in zip(use, zz):
            z, w = snr(N, D, q['x'], q['y'], q['off']); k = w[1:] > .1 * np.median(w[1:]); sc = mad(z[1:][k], 0); Z.append([z[0] / sc, sc, z0 / sc]); sh = np.nan
            if q['kind'] == 'fake':
                a = b = 0.
                for t in range(len(F.t3)):
                    cx, cy = q['c'][t] - [X0, Y0]
                    if 5 <= cx < W - 5 and 5 <= cy < H - 5: s = np.s_[t, cy - 5:cy + 6, cx - 5:cx + 6]; a += float((q['K'][t] * (R[s] - R0[s])).sum()); b += q['flux'] * float((q['K'][t]**2).sum())
                sh = a / b if b else np.nan
            S.append(sh)
        Z, S = np.array(Z), np.array(S); fk = np.array([q['kind'] == 'fake' for q in use]); V = np.array([q['V'] for q in use]); u = lambda k: round(float(k), 4)
        res['methods'][m] = dict(noise_all=u(nall), noise_pixel=[u(v) for v in np.percentile(px, [10, 25, 50, 75, 90])], share_median=u(np.nanmedian(S[fk])), share_16_84=[u(v) for v in np.nanpercentile(S[fk], [16, 84])], share_by_V={str(v): u(np.nanmedian(S[fk & (V == v)])) for v in np.unique(V[fk])},
            sn_median=u(np.median(Z[fk, 0])), sn_by_V={str(v): u(np.median(Z[fk & (V == v), 0])) for v in np.unique(V[fk])}, over5={str(v): u((Z[fk & (V == v), 0] >= 5).mean()) for v in np.unique(V[fk])}, over7p5={str(v): u((Z[fk & (V == v), 0] >= 7.5).mean()) for v in np.unique(V[fk])}, scatter_random_median=u(np.median(Z[:, 1])), known={use[i]['name']: u(Z[i, 0]) for i in np.where(~fk)[0]}, bins_dropped=int((~good).sum()), sn=[u(v) for v in Z[:, 0]], share=[u(v) for v in S], sn_without_fake=[u(v) for v in Z[:, 2]])
        a = np.array(res['methods'][M[0]]['sn'])
        if m != M[0]: res['methods'][m]['ratio_to_first'] = dict(all=boot(a[fk], Z[fk, 0]), **{str(v): boot(a[fk & (V == v)], Z[fk & (V == v), 0]) for v in np.unique(V[fk])}, faint_21_22p5=boot(a[fk & (V > 20.5)], Z[fk & (V > 20.5), 0]))
        if m != M[0]:      # second view of the same comparison: median over the objects of (S/N here / S/N of the first method), objects that the first sees at 4 or more
            k = fk & (a >= 4); p = Z[k, 0] / a[k]; g = np.random.default_rng(1); b = np.median(p[g.integers(0, len(p), (10000, len(p)))], 1); res['methods'][m]['median_of_ratios'] = [u(np.median(p)), *[u(v) for v in np.percentile(b, [2.5, 97.5])], int(k.sum())]
        q = res['methods'][m]; print(m, 'noise', q['noise_all'], q['noise_pixel'], 'share', q['share_median'], q['share_by_V'], 'S/N', q['sn_median'], q['sn_by_V'], 'scatter', q['scatter_random_median'], 'known', q['known'], 'ratio', q.get('ratio_to_first'), flush=True)
        json.dump(res, open(out, 'w'), indent=1)
