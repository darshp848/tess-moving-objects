#!/usr/bin/env python3
"""Sum a strip of raw frames along the orbits of a two-sector link.  link_strip.py TRACKS.json C_TOOLS_DIR SECTOR CAM CCD STRIP.npz OUT.json"""
import sys, os, json, math, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [R, sys.argv[2]]
import link, ephem
from search import known
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates
T = json.load(open(sys.argv[1])); sec, cam, ccd = map(int, sys.argv[3:6]); Z = np.load(sys.argv[6]); r0, c0 = int(Z['r0']), int(Z['c0']); t = Z['t'] - Z['bc'] + 2457000.0      # spacecraft TDB
SH = (lambda v: [v, 0]) if os.environ.get('AXIS') == 'x' else (lambda v: [0, v])      # direction across the path
ARC = os.environ.get('CHAIN')                # orbits from an arc.py chain instead of a two-sector link (TRACKS is then the start file)
if not ARC: f = link.fit(T); D = link.Data(sorted(T, key=lambda q: q['line']['start'])); p, _, cov = link.lm(D, np.array(f['par'])); P = p + 1.5 * np.random.default_rng(0).multivariate_normal(np.zeros(6), cov, 3000, method='eigh'); P[0] = p
if ARC:
    import pickle; sys.path.insert(0, os.path.join(R, 'tools', 'b')); import arc
    AP = arc.Path(T); C_ = pickle.load(open(ARC, 'rb')); P = C_['chain'][np.random.default_rng(0).choice(len(C_['chain']), 3000)]; P[0] = C_['chain'][C_['z'].argmax()]; p = np.median(P, 0); cov = np.cov(P.T)
w = known.wcs_of(known.field(sec, cam, ccd)); tn = np.linspace(t[0], t[-1], 60); ob = ephem.tess(tn); X = np.empty((len(P), len(t), 2))
if ARC:
    hel = np.array([np.ravel(known.tess(sec)(q - 2457000)) - np.ravel(known.sun_state(q)[0]) for q in tn])
    for a0 in range(0, len(P), 200):
        U = AP.sky(P[a0:a0 + 200], tn - 2400000.5, hel)
        for i, u in enumerate(U): x, y = known.sky2pix(w, *known.unit2sky(u.T)); X[a0 + i] = CubicSpline(tn, np.c_[x, y])(t)
for i, q in enumerate([] if ARC else P):
    u = link.model(q, D.F, D.o0, D.t0, tn, ob, link.PT[0], link.PP, link.MASS); x, y = known.sky2pix(w, np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360, np.degrees(np.arcsin(u[:, 2] / np.linalg.norm(u, axis=1)))); X[i] = CubicSpline(tn, np.c_[x, y])(t)
np.save(sys.argv[7] + '.path.npy', X[:1]); print('path of the best orbit, start mid end', X[0][[0, len(t) // 2, -1]].round(1).tolist(), 'spread at mid', np.ptp(X[:, len(t) // 2], 0).round(1), flush=True)
I = Z['cube'].astype('f4'); I[~np.isfinite(I)] = 0
INJ = [tuple(map(float, v.split(','))) for v in os.environ.get('INJECT', '').split() if v]      # "dy,flux dy,flux": sources beside the path, put into the raw strip
for dy, fl in INJ:
    for k, (x, y) in enumerate(X[0] + SH(dy)):
        ix, iy = int(round(x)) - c0, int(round(y)) - r0
        if 3 <= ix < I.shape[2] - 3 and 3 <= iy < I.shape[1] - 3: oy, ox = np.mgrid[-3:4, -3:4]; I[k, iy - 3:iy + 4, ix - 3:ix + 4] += fl * np.exp(-((ox + ix + c0 - x) ** 2 + (oy + iy + r0 - y) ** 2) / (2 * .85 ** 2)) / (2 * np.pi * .85 ** 2)
d = I - np.median(I, 0); n, ny, nx = d.shape
from scipy.ndimage import median_filter, zoom
cell = 30; H_, W_ = ny // cell, nx // cell; bg = np.median(d[:, :H_ * cell, :W_ * cell].reshape(n, H_, cell, W_, cell).transpose(0, 1, 3, 2, 4).reshape(n, H_, W_, -1), 3)      # smooth background, cells of 30 px
gy, gx = np.clip((np.arange(ny) + .5) / cell - .5, 0, H_ - 1), np.clip((np.arange(nx) + .5) / cell - .5, 0, W_ - 1); GY, GX = np.meshgrid(gy, gx, indexing='ij')
for k in range(n): d[k] -= map_coordinates(bg[k], [GY, GX], order=1, mode='nearest')
rough = np.median(abs(d[:, :, ::3]), (1, 2)); lv = np.median(I, (1, 2)); keep = (rough < float(os.environ.get('RMAX', 2)) * np.median(rough)) & (lv < float(os.environ.get('LMAX', 2)) * np.median(lv)); print('bins kept', keep.sum(), 'of', n, flush=True)
d, X, t, n = d[keep], X[:, keep], t[keep], int(keep.sum())
del I, bg; E = np.zeros_like(d); V = np.full_like(d, 1e9); NC, NS = int(os.environ.get('NC', 32)), int(os.environ.get('NS', 28)); BL = int(os.environ.get('BL', 75))
for a in range(0, nx, BL):
    for c in range(0, ny, 75):
        B = d[:, c:c + 75, a:a + BL]; sh = B.shape; B = B.reshape(n, -1); s = 1.4826 * np.median(abs(B - np.median(B, 0)), 0) + 1e-3; bn = np.maximum(1.4826 * np.median(abs(B / s), 1), .5); Y = np.clip(B / s / bn[:, None], -4, 4); ev, U = np.linalg.eigh(Y @ Y.T); U = U[:, -NC:]; tt = (t - t[0]) / (t[-1] - t[0])
        Q = np.linalg.qr(np.c_[U, np.stack([np.interp(tt, np.linspace(0, 1, NS), np.eye(NS)[k]) for k in range(NS)], 1) / bn[:, None]])[0]; M = B / bn[:, None]; e = M - Q @ (Q.T @ M)
        for _ in range(3): s = 1.4826 * np.median(abs(e), 0) + 1e-3; m = M - e; cl = m + np.clip(e, -4 * s, 4 * s); e = M - Q @ (Q.T @ cl)
        s = 1.4826 * np.median(abs(e), 0) + 1e-3; b = np.maximum(1.4826 * np.median(abs(e / s), 1), .5); v = (s[None] * b[:, None] * bn[:, None]) ** 2; e = e * bn[:, None]
        E[:, c:c + 75, a:a + BL] = np.clip(e, -6 * np.sqrt(v), 6 * np.sqrt(v)).reshape(sh); V[:, c:c + 75, a:a + BL] = v.reshape(sh)
g = np.exp(-np.arange(-3, 4) ** 2 / (2 * .85 ** 2)); g /= g.sum(); K = np.outer(g, g)
from scipy.ndimage import correlate1d
W = 1 / V; del V, d; N_ = correlate1d(correlate1d(E * W, g, 1), g, 2); D_ = correlate1d(correlate1d(W, g * g, 1), g * g, 2)
def sums(X):
    m, k = X.shape[:2]; q = [np.tile(np.arange(k), m), (X[..., 1] - r0).ravel(), (X[..., 0] - c0).ravel()]; a, b = (np.stack([map_coordinates(M[i], [X[:, i, 1] - r0, X[:, i, 0] - c0], order=1, cval=0) for i in range(k)], 1) for M in (N_, D_)); return a, b
def sn(X): a, b = sums(X); return a.sum(1) / np.sqrt(np.maximum(b.sum(1), 1e-9))
for dy, fl in INJ: a, b = sums(X[:1] + SH(dy)); print('INJECTED', dy, 'px, flux', fl, '-> raw S/N', round(float(a.sum() / math.sqrt(b.sum())), 2), 'measured flux', round(float(a.sum() / b.sum()), 2), flush=True)
rng = np.random.default_rng(1); nul = []
for k in range(40):
    dy = rng.choice([-1, 1]) * rng.uniform(6, 30)
    if INJ and min(abs(dy - v) for v, _ in INJ) < 5: continue
    nul.append(sn(X[::3] + SH(dy)))
sc = 1.4826 * np.median(abs(np.concatenate(nul) - np.median(np.concatenate(nul)))); inj = [round(float((lambda q: q[0].sum() / math.sqrt(q[1].sum()))(sums(X[:1] + SH(dy))) / sc), 1) for dy, _ in INJ]; print('scale', round(float(sc), 2), 'injected S/N scaled', list(zip(INJ, inj)), 'largest shifted', round(float(max(v.max() for v in nul) / sc), 1), flush=True)
if os.environ.get('HIDE'): sys.exit()
raw = sn(X); back = sn(X[:, ::-1]); i = raw.argmax(); a, b = sums(X[[i]]); sg = [round(float(a[0][s].sum() / math.sqrt(max(b[0][s].sum(), 1e-9)) / sc), 1) for s in np.array_split(np.arange(len(t)), 8)]
out = dict(best=float(raw.max() / sc), scale=float(sc), null_max=[round(float(v.max() / sc), 2) for v in nul], backwards_max=float(back.max() / sc), segments=sg, flux=float(a.sum() / b.sum()), best_path=X[i][[0, len(t) // 2, -1]].round(2).tolist(), par=P[i].tolist(), sigma_from_centre=float(np.sqrt(max((P[i] - p) @ np.linalg.pinv(cov) @ (P[i] - p), 0))), bins=len(t), frames=int(Z['n'].sum()))
json.dump(out, open(sys.argv[7], 'w'), indent=1); print({k: v for k, v in out.items() if k != 'par'})
q = X[i]; H = 12; S_ = 0; w_ = 0
for k, (x, y) in enumerate(q):
    yy, xx = np.mgrid[-H:H + 1, -H:H + 1]; S_ = S_ + map_coordinates(N_[k], [yy + y - r0, xx + x - c0], order=1, cval=0); w_ = w_ + map_coordinates(D_[k], [yy + y - r0, xx + x - c0], order=1, cval=0)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.figure(figsize=(4, 4)); plt.imshow(S_ / np.sqrt(np.maximum(w_, 1e-9)) / sc, origin='lower', cmap='gray', extent=[-H - .5, H + .5, -H - .5, H + .5]); plt.colorbar(); plt.title(f'S{sec} {cam}-{ccd} along the linked orbit'); plt.tight_layout(); plt.savefig(sys.argv[7].replace('.json', '.png'), dpi=80)
