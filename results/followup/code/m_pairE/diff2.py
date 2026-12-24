"""Difference test for image A (addition 1 of the 17:15 entry), low memory: normal equations in blocks. i images of 11 October 2017, 11 x 11 pixel free kernel, artificial stars put into A before the kernel is solved."""
import sys; from look2 import *
from scipy.ndimage import map_coordinates, maximum_filter; from scipy.signal import fftconvolve
F = Field('A', 0); c0 = [c for c in F.C if c.meta['ccd'] == 'N25'][0]; F.C = [c0]; ra, dec, cd, cat, chi = F.ra, F.dec, F.cd, F.cat, F.chi; H = 125 / srch.P
x0, y0 = map(float, c0.pix(ra, dec)); j0, j1, i0, i1 = [int(v) for v in (max(0, x0 - H), min(c0.a.shape[1], x0 + H), max(0, y0 - H), min(c0.a.shape[0], y0 + H))]; yy, xx = np.mgrid[i0:i1, j0:j1]; R, De = c0.sky(xx, yy); R = R - c0.off[0] / 3600 / cd; De = De - c0.off[1] / 3600; st, ns = inj_star.star(c0, cat, 'mag_i', cd)
S = [x for x in json.load(open('/home/user/pairE_data/lists/set_A.json')) if x['key'][4:10] == '171011' and x['filt'] == 'i']; T = np.zeros(R.shape, 'f4'); W = np.zeros(R.shape, 'f4'); tv = 0
for x in S:
    o = F.load(x, False)
    if o is None or not np.isfinite(o.zp): continue
    u, v = o.pix(R + o.off[0] / 3600 / cd, De + o.off[1] / 3600); t = map_coordinates(o.d, [v, u], order=3, cval=0.); g = map_coordinates(o.bad.astype('f4'), [v, u], order=1, cval=1.) < .01; sc = 10**(-.4 * (o.zp - c0.zp)); T += np.where(g, t * sc, 0); W += g; tv = max(tv, float(np.median(o.sd)) * sc); print('template', x['key'], x['ccd'], 'FWHM %.2f"' % (o.fw * srch.P), 'good share %.2f' % g.mean(), flush=True); del o, t, u, v; gc.collect()
T = np.where(W > 0, T / np.maximum(W, 1), 0).astype('f4'); K = 5; tb = (W == 0) | (T > 25000) | (T < -10 * tv); print('template pixels saturated or below -10 sigma', int((tb & (W > 0)).sum())); T[tb] = 0; bm = maximum_filter(tb, 2 * K + 1); bm[:K] = bm[-K:] = True; bm[:, :K] = bm[:, -K:] = True
brt = np.full(R.shape, 99., 'f4')
for k in np.where((cat['mag_i'] < 18) & (abs(cat['ra'] - ra) * cd * 3600 < 135) & (abs(cat['dec'] - dec) * 3600 < 135))[0]: brt = np.minimum(brt, np.hypot((R - cat['ra'][k]) * cd, De - cat['dec'][k]) * 3600)
sd0 = c0.sd[i0:i1, j0:j1]; bad0 = c0.bad[i0:i1, j0:j1]; d0 = c0.d[i0:i1, j0:j1].copy(); Tp = np.pad(T, K)
def run(d, clip=None, it=0):
    m = bm | bad0 | (brt < 5) | (False if clip is None else clip); var = sd0**2 + np.maximum(d, 0) / 3.7; w = np.where(m, 0, 1 / np.sqrt(var + (np.maximum(np.maximum(d, T), 0) * .02)**2)); M = np.zeros((122, 122)); y = np.zeros(122); ny, nx = d.shape
    for a in range(0, ny, 60):
        e = min(ny, a + 60); B = np.stack([Tp[a + K - p:e + K - p, K - q:nx + K - q] for p in range(-K, K + 1) for q in range(-K, K + 1)] + [np.ones((e - a, nx), 'f4')]).reshape(122, -1); ww = w[a:e].ravel(); g = ww > 0; B = (B[:, g] * ww[g]).astype('f8'); M += B @ B.T; y += B @ (d[a:e].ravel()[g] * ww[g])
    q = np.linalg.solve(M + np.eye(122) * np.trace(M) * 1e-10, y); mod = fftconvolve(T, q[:121].reshape(11, 11), mode='same') + q[121]
    if it < 3: return run(d, maximum_filter(abs(d - mod) * w > 6, 3) & ~bm, it + 1)
    b = copy.copy(c0); b.bad = bm | bad0; b.d = np.where(b.bad, 0, d - mod); b.a = b.d; b.sd = np.sqrt(var + (q[:121]**2).sum() * tv**2 / max(1, W.max())); b.x0, b.y0 = c0.x0 + j0, c0.y0 + i0; b.q = None; b.filter(); return b, q
def cand(b):
    x, y = b.peaks(5.); O_ = []
    for k in range(len(x)):
        m = b.mag(b.fl[y[k], x[k]]); g = b.gfit(x[k], y[k]); w = g[3] / c0.fw if g else np.nan; rr, dd = b.sky(g[0], g[1]) if g else b.sky(x[k], y[k]); why = []
        if not 20 <= m <= 22: why.append('mag')
        if not .7 <= w <= 1.4: why.append('width')
        if brt[y[k], x[k]] < 1.5: why.append('bright star')
        O_.append(dict(e=float((rr - c0.off[0] / 3600 / cd - ra) * cd * 3600), n=float((dd - c0.off[1] / 3600 - dec) * 3600), sn=float(b.sn[y[k], x[k]]), mag=float(m), w=float(w), why=why))
    return O_
b, q = run(d0); print('kernel sum %.3f' % q[:121].sum(), 'S/N scale %.2f' % b.snsc, 'limit in the difference %.2f' % b.mag(5 * np.median(b.fe[np.isfinite(b.fe)]))); Q = cand(b); ins = [s for s in Q if chi(s['e'], s['n']) < LIM]; print('peaks', len(Q), 'passing', sum(not s['why'] for s in Q), '| in the region', len(ins), 'passing', sum(not s['why'] for s in ins))
for s in ins: print('   E %.1f N %.1f S/N %.1f mag %.2f width %.2f' % (s['e'], s['n'], s['sn'], s['mag'], s['w']), 'PASS' if not s['why'] else s['why'])
rng = np.random.default_rng(4); N = hit = 0
while N < 200:
    o = rng.uniform(-85, 85, 2)
    if chi(*o) < 12: continue
    N += 1; hit += any(not s['why'] and chi(s['e'], s['n'], o) < LIM for s in Q)
print('shifted regions with a passing peak: %d of 200' % hit, flush=True); L = np.linalg.cholesky(F.cov); rec = {}
for m in (20.5, 21., 21.5, 22.):
    k = n = 0; why = {}
    for rnd in range(6):
        P = []
        while len(P) < 10:
            u = rng.normal(size=2); z = L @ u
            if (u**2).sum() < LIM and all(np.hypot(*(z - v)) > 7 for v in P): P.append(z)
            elif rng.random() < .02: break
        d = d0.copy()
        for z in P:
            x, y = map(float, c0.pix(ra + (z[0] + c0.off[0]) / 3600 / cd, dec + (z[1] + c0.off[1]) / 3600)); i, j = int(round(y)), int(round(x)); t = sh(st, (y - i, x - j), order=3) * 10**(-.4 * (m - c0.zp)); t = t + rng.normal(size=t.shape) * np.sqrt(np.maximum(t, 0) / 3.7); d[i - i0 - 14:i - i0 + 15, j - j0 - 14:j - j0 + 15] += t
        b, q = run(d); Q_ = cand(b)
        for z in P:
            n += 1; h = [s for s in Q_ if np.hypot(s['e'] - z[0], s['n'] - z[1]) < .8]
            if any(not s['why'] for s in h): k += 1
            else: w = h[0]['why'][0] if h else 'not found'; why[w] = why.get(w, 0) + 1
    rec[str(m)] = (k, n); print('  artificial stars i %.1f: %d of %d recovered (%.0f%%)' % (m, k, n, 100 * k / n), why, flush=True)
json.dump(dict(inside=ins, shifted=[hit, 200], recovered=rec), open('/home/user/pairE_data/diff_A.json', 'w'), indent=1); print('peak memory GB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)
