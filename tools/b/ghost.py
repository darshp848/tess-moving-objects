#!/usr/bin/env python3
"""Is a TESS peak an object in space or a detector effect?  ghost.py RESULT.json X STRIP.npz   (strip.py makes the strip)
1. S/N on the path against the size of the TESS-orbit parallax: 1 for a real object, 0 for something fixed to another cause.
2. The same path in the other three outputs of the CCD (crosstalk), copied and mirrored.
Uses its own cleaning (median, row background, principal components away from the path) and simple 3x3 sums."""
import sys, os, json, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.environ.get('LEAD_DIR', os.path.dirname(os.path.dirname(H)))]
from search import geom, known
from archives import earth
from scipy.ndimage import median_filter, gaussian_filter
R = json.load(open(sys.argv[1])); x0 = float(sys.argv[2]); Z = np.load(sys.argv[3]); r0 = int(Z['r0'])
h = max((h for h in R['peaks']['fwd'] if abs(h['x'] - x0) < 1), key=lambda h: h['z']); t = Z['t']; tref = R['tref']
fd = known.field(R['sector'], R['cam'], R['ccd']); w = known.wcs_of(fd); obs = geom.observer(t)
def path(alpha, d=h['delta'], dva=0., dvb=0.):
    """Path with the TESS-minus-Earth vector scaled by alpha; same position at tref and same mean speed."""
    E = lambda q: earth(np.atleast_1d(q) + 56999.5).reshape(-1, 3) if False else earth(np.atleast_1d(q) + 56999.5)[0].reshape(-1, 3)
    f = lambda q: (lambda o: o if np.ndim(q) else o[0])(E(q) + alpha * (np.atleast_2d(obs(q)) - E(q)))
    T = geom.Tile(w, h['x'], h['y'], t, f, tref); A = np.linalg.pinv(np.c_[np.ones(len(t)), t - tref])[1]; v = np.array([h['va'], h['vb']])
    for _ in range(4):
        g = lambda v: A @ T.path(d, v[0], v[1]); J = np.c_[(g(v + [1e-4, 0]) - g(v)) / 1e-4, (g(v + [0, 1e-4]) - g(v)) / 1e-4]; v = v + np.linalg.solve(J, V + [dva, dvb] - g(v))
    P = T.path(d, *v); return P + [h['x'], h['y']]
V = np.array([h['vx'], h['vy']])
I = Z['cube'].astype('f8'); I = np.where(np.isfinite(I), I, np.nanmedian(I)); D = I - np.median(I, 0)
P1 = path(1.); cols = lambda P: (max(0, int(P[:, 0].min()) - 60), min(2048, int(P[:, 0].max()) + 60))
def clean(c0, c1, P):
    d = D[:, :, c0:c1].copy(); T, ny, nx = d.shape
    d -= np.median(d, 2, keepdims=True); yy, xx = np.mgrid[:ny, :nx]; K = np.hypot(xx[None] + c0 - P[:, 0, None, None], yy[None] + r0 - P[:, 1, None, None]) < 3.5
    X = np.where(K, 0, d).reshape(T, -1); s = 1.4826 * np.median(abs(X), 0) + 1e-3; Y = np.clip(X / s, -4, 4); U = np.linalg.svd(Y @ Y.T)[0][:, :25]
    tt = np.linspace(-1, 1, T); B = np.c_[U, np.stack([np.interp(tt, np.linspace(-1, 1, 14), np.eye(14)[i]) for i in range(14)], 1)]
    W = (~K).reshape(T, -1).astype('f8'); G = np.einsum('ti,tj,tp->pij', B, B, W, optimize=True) + 1e-9 * np.eye(B.shape[1]); c = np.linalg.solve(G, (B.T @ X).T[..., None])[..., 0]
    e = d.reshape(T, -1) - B @ c.T; e2 = np.where(W > 0, e, np.nan); s = 1.4826 * np.nanmedian(abs(e2), 0) + 1e-3; m = np.median(s); b = np.nanmedian(abs(e2 / s), 1) * 1.4826; b = np.where(np.isfinite(b), b, 9)
    v = (s[None] * np.maximum(b, .7)[:, None]) ** 2; e = np.clip(e, -8 * np.sqrt(v), 8 * np.sqrt(v)); return e.reshape(d.shape), (1 / v).reshape(d.shape)
g = np.exp(-np.add.outer(np.arange(-3, 4) ** 2, np.arange(-3, 4) ** 2) / (2 * .85 ** 2)); g /= g.sum()
def sums(e, iv, c0, P, sel=None):
    """Matched-filter sums per bin with a 0.85-pixel Gaussian at the sub-pixel place."""
    a = np.zeros(len(P)); b = a.copy(); o = np.arange(-3, 4)
    for k, (x, y) in enumerate(P):
        ix, iy = int(round(x)), int(round(y)); X, Y = ix - c0, iy - r0
        if X < 3 or Y < 3 or X > e.shape[2] - 4 or Y > e.shape[1] - 4: continue
        G = np.exp(-((o[None] + ix - x) ** 2 + (o[:, None] + iy - y) ** 2) / (2 * .85 ** 2)) / (2 * np.pi * .85 ** 2); q = iv[k, Y - 3:Y + 4, X - 3:X + 4]
        a[k] = (e[k, Y - 3:Y + 4, X - 3:X + 4] * G * q).sum(); b[k] = (G * G * q).sum()
    return a, b
c0, c1 = cols(P1); e, iv = clean(c0, c1, P1); rng = np.random.default_rng(0)
nul = []
for _ in range(400):
    P = P1 + [rng.uniform(-40, 40), rng.choice([-1, 1]) * rng.uniform(6, 25)]; a, b = sums(e, iv, c0, P)
    if (b > 0).mean() > .8: nul.append(a.sum() / math.sqrt(b.sum()))
sc = 1.4826 * np.median(abs(np.array(nul) - np.median(nul))); a, b = sums(e, iv, c0, P1); print(f'S/N on path {a.sum() / math.sqrt(b.sum()) / sc:.1f} (scale {sc:.2f}, {len(nul)} nearby paths), flux {a.sum() / b.sum():.2f} e/s')
print('alpha  best S/N over distance and small shifts')
best = {}
for al in ([] if 'crosstalk' in sys.argv else np.arange(-1, 3.01, .25)):
    q = (-9, None)
    for d in np.geomspace(4.5, 16, 12):
        P = path(al, d)
        for dx in (-.6, -.3, 0, .3, .6):
            for dy in (-.6, -.3, 0, .3, .6):
                a, b = sums(e, iv, c0, P + [dx, dy]); s = a.sum() / math.sqrt(b.sum()) / sc
                if s > q[0]: q = (s, round(float(d), 1), dx, dy)
    best[al] = q[0]; print(f'{al:5.2f}  {q[0]:.2f}  d {q[1]} shift {q[2:]}', flush=True)
if best:
    al = np.array(list(best)); z2 = np.array(list(best.values())) ** 2 / 2; k = z2.argmax(); k = min(max(k, 2), len(al) - 3); f = np.polyfit(al[k - 2:k + 3], z2[k - 2:k + 3], 2)
    print(f'parallax amplitude {-f[1] / 2 / f[0]:.2f} +- {1 / math.sqrt(max(-2 * f[0], 1e-9)):.2f}   (1 = object seen from TESS, 0 = none)')
out = int(h['x']) // 512
for o in range(4):
    for mir in (0, 1):
        if o == out and not mir: continue
        Q = P1.copy(); u = P1[:, 0] - 512 * out; Q[:, 0] = 512 * o + (511 - u if mir else u); q0, q1 = cols(Q); q0, q1 = max(0, q0), min(2048, q1)
        if q1 - q0 < 40: continue
        e2, i2 = clean(q0, q1, Q); a, b = sums(e2, i2, q0, Q); print(f'output {o} {"mirrored" if mir else "copied"}: S/N {a.sum() / math.sqrt(max(b.sum(), 1e-9)) / sc:.1f} flux {a.sum() / max(b.sum(), 1e-9):.2f}, bins {np.mean(b > 0):.2f}')
