"""Forced sum along the orbits of a linked pair in a cleaned cube.
python tools/p/forced.py CUBEDIR MODE F1 M1 X1 Y1 F2 M2 X2 Y2 [ncontrol]"""
import sys, numpy as np, lite, third
from lite import link, ephem, known
from search.stack import Field
from search.clib import direct
from search import clean
a = sys.argv; F = Field(a[1], a[2]); t = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (3, 7)]; q, D, P = third.cloud(t, 400); rng = np.random.default_rng(4)
tn = np.linspace(F.t[0], F.t[-1], 25); n0 = link.model(P[0], D.F, D.o0, D.t0, np.array([F.tref + 2457000]), ephem.tess([F.tref + 2457000]), link.PT[0], link.PP, link.MASS)[0]; ts = tn + 2457000 - ephem.tess(tn + 2457000) @ n0 / link.C; o = ephem.tess(ts)
def path(p):
    u = link.model(p, D.F, D.o0, D.t0, ts, o, link.PT[0], link.PP, link.MASS); s = np.array(known.unit2sky(u.T)); x, y = known.sky2pix(F.w, *s); return np.stack([np.interp(F.t, tn, x), np.interp(F.t, tn, y)], 1)
Q = np.array([path(p) for p in P]); Q = Q[np.isfinite(Q).all((1, 2))]; mid = Q[:, len(F.t) // 2]; print('paths', len(Q), 'mid x', np.percentile(mid[:, 0], [2.5, 50, 97.5]).round(1), 'y', np.percentile(mid[:, 1], [2.5, 50, 97.5]).round(1), 'share of bins on the CCD', ((Q[0] > 1) & (Q[0] < 2046)).all(1).mean().round(2))
_, k = np.unique(np.rint(Q[:, [0, len(F.t) // 2, -1]].reshape(len(Q), -1) / 1.), axis=0, return_index=True); Q = Q[k]; g = np.arange(-3, 3.1, .75); O = np.array([(x, y) for x in g for y in g if x * x + y * y <= 9.1]); print(len(Q), 'separate paths,', len(O), 'offsets each')
def score(dx, dy, full=False):
    z = []; W = []
    for q in Q:
        X = q[None] + O[:, None] + [dx, dy]; n, b = direct(F.N, F.D, X[..., 0], X[..., 1], np.zeros(len(F.t), 'i4'), 1, clean.UN, clean.UD); z.append(n[:, 0] / np.sqrt(np.maximum(b[:, 0], 1e-3)) * (b[:, 0] > 1)); W.append((n[:, 0], b[:, 0]))
    z = np.array(z); i = np.unravel_index(z.argmax(), z.shape); return (z[i], i, W[i[0]][0][i[1]], W[i[0]][1][i[1]]) if full else z[i]
z, i, n, b = score(0, 0, True); N = int(a[11]) if len(a) > 11 else 400; c = []
while len(c) < N:
    dx, dy = rng.uniform(-400, 400, 2)
    if not 40 < np.hypot(dx, dy) < 400 or not (0 < mid[0, 0] + dx < 2047 and 0 < mid[0, 1] + dy < 2047): continue
    c.append(score(dx, dy))
c = np.array(c); r = []        # spread of single random places, to turn the raw sum into S/N
for _ in range(1500): dx, dy = rng.uniform(-300, 300, 2); X = Q[:1] + [dx, dy]; m, w = direct(F.N, F.D, X[..., 0], X[..., 1], np.zeros(len(F.t), 'i4'), 1, clean.UN, clean.UD); r.append(m[0, 0] / np.sqrt(max(w[0, 0], 1e-3))) if w[0, 0] > 1 else None
sd = 1.4826 * np.median(abs(np.array(r) - np.median(r))); f, e = n / b, sd / np.sqrt(b); x = Q[i[0]][len(F.t) // 2] + O[i[1]]
print(f'best S/N {z/sd:.1f} at mid ({x[0]:.1f}, {x[1]:.1f}), flux {f:.2f} +- {e:.2f} e/s'); print('controls: median best %.1f, 95%% %.1f, 99%% %.1f; share at least as high %.3f' % (*(np.percentile(c, [50, 95, 99]) / sd), (c >= z).mean()))
for V in (20.5, 20.8, 21., 21.5): fl = 10**(-.4 * (V - .65 - 20.44)); print(f'  a source of V {V} (T {V-.65:.2f}, {fl:.2f} e/s) would give S/N {fl/e:.1f} before losses in the star subtraction')
