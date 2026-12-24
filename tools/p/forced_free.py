"""Forced sum along the unbound-allowed joint fit, places within 12 px, and along known objects of the CCD as positive controls. Arguments as free.py plus CUBEDIR first."""
import sys, io, contextlib, numpy as np, json
cube = sys.argv[1]; sys.argv = [sys.argv[0]] + sys.argv[2:]
with contextlib.redirect_stdout(io.StringIO()): import free as f
from search.stack import Field; from search.clib import direct; from search import clean; from lite import ephem, link, known
F = Field(cube, 'fast'); D = f.D; p, c = f.fit(f.P[0].copy()); tn = np.linspace(F.t[0], F.t[-1], 25); n0 = F.w.all_pix2world([[1065, 214]], 0)[0]; ts = tn + 2457000 - ephem.tess(tn + 2457000) @ link.unit(*n0) / link.C; u = link.model(p, D.F, D.o0, D.t0, ts, ephem.tess(ts), link.PT[0], link.PP, link.MASS); x, y = known.sky2pix(F.w, *known.unit2sky(u.T)); Q = np.stack([np.interp(F.t, tn, x), np.interp(F.t, tn, y)], 1); z0 = np.zeros(len(F.t), 'i4')
def raw(X): n, b = direct(F.N, F.D, X[..., 0], X[..., 1], z0, 1, clean.UN, clean.UD); return n[:, 0], b[:, 0]
rng = np.random.default_rng(1)
def spread(Q): n, b = raw(Q[None] + rng.uniform(-300, 300, (1500, 1, 2))); k = b > 1; r = n[k] / np.sqrt(b[k]); return 1.4826 * np.median(abs(r - np.median(r)))
g = np.arange(-12, 12.1, .75); O = np.array([(a, b) for a in g for b in g]); V = np.arange(-.6, .61, .15); s = spread(Q); t = (F.t - F.tref)[:, None]
def best(Q, O, V):
    m = (-9,)
    for vx in V:
        for vy in V: n, b = raw(Q[None] + O[:, None] + t[None] * [vx, vy]); z = np.where(b > 1, n / np.sqrt(np.maximum(b, 1e-3)), 0); i = z.argmax(); m = max(m, (z[i], *O[i], vx, vy, n[i] / b[i], 1 / np.sqrt(b[i])))
    return m
m = best(Q, O, V); print(f'free orbit: mid ({Q[len(Q)//2][0]:.1f}, {Q[len(Q)//2][1]:.1f}); best S/N {m[0]/s:.1f} at offset {m[1]:.1f}, {m[2]:.1f} px and speed change {m[3]:.2f}, {m[4]:.2f} px/day; flux {m[5]:.2f} +- {m[6]*s:.2f} e/s')
c = [best(Q + rng.choice([-1, 1], 2) * rng.uniform(40, 300, 2), O, V)[0] / s for _ in range(12)]; print('12 controls of the same size:', np.sort(c).round(1))
for k in known.load_known(F.meta['sector'], F.meta['cam'], F.meta['ccd']):
    if 19 < k['V'] < 22.3 and k['rate_px_day'] < 18 and 100 < k['x'] < 1950 and 100 < k['y'] < 1950 and len(k.get('track', ())) > 3:
        T = np.array(k['track'], float); q = np.stack([np.interp(F.t, T[:, 0], T[:, 1]), np.interp(F.t, T[:, 0], T[:, 2])], 1); m = best(q, O[np.hypot(*O.T) < 2.2], [0.]); e = 10**(-.4 * (k['V'] - .65 - 20.44)); print('known', k['name'], 'V', k['V'], 'rate', k['rate_px_day'], f'r {k["r_au"]}: S/N {m[0]/spread(q):.1f}, flux {m[5]:.2f} e/s, from its V {e:.2f}')
