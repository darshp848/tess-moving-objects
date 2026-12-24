"""New pieces against old ones on one block of made-up data (a few seconds, one core).  TESS_FAST=1 python -m speed.test_kernels"""
import search, time, numpy as np
from search import clean, fast, geom, report, stack
r = np.random.default_rng(1)
def rel(a, b): return float(np.abs(np.asarray(a, 'f8') - b).max() / (np.abs(np.asarray(b, 'f8')).max() + 1e-30))
T, Pn = 626, 136 * 128; t = np.sort(r.uniform(0, 27, T)); nz = r.uniform(.8, 1.4, T)
X = (r.normal(size=(T, Pn)) * nz[:, None] + r.normal(size=(T, 40)).cumsum(0) / 9 @ (r.normal(size=(40, Pn)) * r.gamma(.5, 2, Pn))).astype('f4'); X[r.integers(0, T, 900), r.integers(0, Pn, 900)] += 60; X[100] *= 40
for m, k in (('fast', 1), ('slow', 3)):
    c = clean.CFG[m]; Y = X[:T // k * k].reshape(T // k, k, Pn).mean(1); u = t[:T // k * k].reshape(-1, k).mean(1); a = time.time(); R, sg, s = clean.block(Y.copy(), u, c, nz[:len(u)]); b = time.time(); O = np.empty_like(Y); w, g2, s2 = fast.block(Y.copy(), u, c, nz[:len(u)], O); e = time.time()
    print(m, 'block old %.2f new %.2f s' % (b - a, e - b), 'residual', rel(O / w[:, None], R), 'sigma', np.abs(g2 / sg - 1).max(), 'scale', np.abs(s2 / s - 1).max())
    # everything from the residual to int8, one block with two neighbours that are copies
    shp = (136, 128); sg = np.maximum(sg, .6 * np.percentile(sg, 20)).reshape(shp); a = time.time(); q = R.reshape(len(u), *shp); q = np.clip(q / (sg[None] * s[:, None, None]), -5, 5); G = len(u) // c['red']; v = q[:G * c['red']].reshape(G, c['red'], *shp).mean(1)
    rho = np.maximum(1, c['red'] * np.median(v * v, 0) / .455 / np.maximum(np.median(q * q, 0) / .455, .05) / 1.6) if m == 'slow' else np.maximum(1, c['red'] * (v * v).mean(0) / np.maximum((q * q).mean(0), .05) / 1.2)
    q = q / np.sqrt(rho); sd = sg[None] * s[:, None, None] * np.sqrt(rho); r1 = np.concatenate([q / sd] * 3, 2); i1 = np.concatenate([1 / sd**2] * 3, 2); mk = [(5, 60, 128 + 3), (5, 61, 128 + 3), (9, 4, 127), (9, 5, 256), (200, 70, 190)]
    for z in mk: r1[z] = 0; i1[z] = 0
    K = np.outer(*[np.exp(-(np.arange(7) - 3.1)**2 / 3)] * 2).astype('f4'); K /= K.sum(); n = clean.corr(r1[:, :, 124:260], K)[:, 4:132, 4:132]; v = clean.corr(i1[:, :, 124:260], K * K)[:, 4:132, 4:132]
    bad = (np.abs(n[:, ::2, ::2]) > 4 * np.sqrt(np.maximum(v[:, ::2, ::2], 1e-9))).mean((1, 2)); bad = bad > max(.01, 3 * np.median(bad) + .005); bad[:] = False if bad.mean() > .25 else bad; n[bad] = 0; v[bad] = 0; g = float(np.median(v[~bad]))
    N1 = np.rint(np.clip(n / np.sqrt(g) * clean.UN, -127, 127)).astype('i1'); D1 = np.rint(np.clip(v / g * clean.UD, 0, 127)).astype('i1'); b = time.time()
    ia = np.empty(Pn, 'f4'); p = fast.p; sf = np.ascontiguousarray(sg.ravel(), 'f4'); fast.L.finish(p(O), len(u), Pn, p(w), p(s2), p(sf), 5., c['red'], int(m == 'slow'), p(ia)); ib = 1 / s2**2; A = [O.copy().reshape(-1, *shp) for _ in range(3)]; ms = []
    for y0, y1, y2 in mk: A[y2 // 128][y0, y1, y2 % 128] = 0; ms.append((y0, y1, y2 - 128))
    q = np.array(sorted(ms), 'i4'); N2 = np.zeros((len(u), 128, 128), 'i1'); D2 = N2.copy(); V = lambda L: (fast.P * 3)(*map(p, L)); g2 = fast.L.filt(V(A), V([ia] * 3), V([ib] * 3), len(u), 136, 4, 128, p(K), p(q), len(q), clean.UN, clean.UD, p(N2), p(D2), 128, 0, 0); e = time.time()
    dN, dD = np.abs(N1.astype(int) - N2), np.abs(D1.astype(int) - D2); print('   filter old %.2f new %.2f s' % (b - a, e - b), 'norm', g2 / g - 1, 'dropped bins', bad.sum(), 'N differs', (dN > 0).mean(), dN.max(), 'D differs', (dD > 0).mean(), dD.max())
Xt = r.uniform(0, 300, (900, 1, 2)) + r.normal(size=(900, 9, 2)); keep = []
for i in range(900):
    if any((np.hypot(*(Xt[i] - Xt[j]).T) < 6).sum() >= 2 for j in keep): continue
    keep.append(i)
print('dedupe equal', keep == fast.unique_tracks(Xt), len(keep))
