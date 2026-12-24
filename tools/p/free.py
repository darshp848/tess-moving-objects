"""Joint fit without the wall at the escape speed and without the prior on radial speed. Same arguments as third.py: F1 M1 X1 Y1 F2 M2 X2 Y2, then CCDs like 100-1-2"""
import sys, numpy as np, lite, third, ahead, desk
from lite import link, ephem, known
a = sys.argv; t = [third.track(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in (1, 5)]; q, D, P = third.cloud(t, 5); desk.fast_lm(D, P[0], 1); A = D.pk
def res(p, vr=None): r = desk._res(p, *A)[:8]; return r if vr is None else np.r_[r, (p[5] / (np.sqrt(2 * link.GM * p[4]) * p[4]) - vr) * 1e3]
def fit(p, vr=None):
    lam = 1e-3; r = res(p, vr); c = r @ r
    for _ in range(60):
        J = np.stack([(res(p + np.eye(6)[k] * link.STEP[k], vr) - r) / link.STEP[k] for k in range(6)], 1); M = J.T @ J
        for _ in range(10):
            s = p - np.linalg.lstsq(M + lam * np.diag(np.diag(M)), J.T @ r, rcond=None)[0]; rn = res(s, vr); cn = rn @ rn
            if np.isfinite(cn) and cn < c: d = c - cn; p, r, c = s, rn, cn; lam /= 8; break
            lam *= 6
        else: break
        if d < 1e-6: break
    return p, c
print('bound fit: chi2 %.2f' % q['chi2']); ts = [tuple(map(int, c.split('-'))) for c in a[9:]]; ahead.headers([s for s, *_ in ts])
def where(p):
    o = []
    for s, c, k in ts:
        h = ahead.H[s, c, k]; tm = np.array([(h['t0'] + h['t1']) / 2 + 2457000]); u = link.model(p, D.F, D.o0, D.t0, tm, ephem.tess(tm), link.PT[0], link.PP, link.MASS); x, y = known.sky2pix(ahead.cen(s, c, k)[0], *known.unit2sky(u.T)); o.append(f'S{s} {c}-{k} ({x[0]:.0f}, {y[0]:.0f})')
    return ' '.join(o)
p, c = fit(P[0].copy()); e = link.elements(D, p); print('free fit: chi2 %.2f' % c, {k: round(float(v), 3) for k, v in e.items()}, where(p))
for vr in np.linspace(-1.2, 1.2, 13): p, c = fit(P[0] * [1, 1, 1, 1, 1, 1], vr); e = link.elements(D, p); print('radial speed %.1f of escape: chi2 %.1f' % (vr, c), {k: round(float(v), 2) for k, v in e.items()}, where(p), 'distances', np.round([1 / p[4]], 2))
