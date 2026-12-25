"""Orbit from old and new positions; residuals; miss of other measured frames. usage: refit.py OBJ [W ID ...]"""
import sys, json, numpy as np, pred; from scipy.stats import chi2
o = sys.argv[1]
for nw in (False, True): s, f = pred.fit(o, nw); e = s.el(f[0]); print('old + new' if nw else 'old', s.n, 'positions', s.nights, 'nights chi2 %.1f dof %d chance %.3f' % (f[1], 2*s.n-6, chi2.sf(f[1], 2*s.n-6)), {k: round(float(v), 5) for k, v in e.items()})
d = s.miss(f[0]); [print('  ', u[:19], t, '%+.3f %+.3f  err %.3f %.3f  sigma %.1f %.1f' % (*m, *g, *(m / g))) for u, t, m, g in zip(s.utc, s.stn, d, s.sg)]
if len(sys.argv) > 3:
    W = sys.argv[2]
    for k in sys.argv[3:]:
        m = json.load(open(f'{W}out/{k}.json'))
        if 'ra' not in m: continue
        ra, de, C = pred.at(s, f, [m['mid']], [m['stn']]); print(k, m['mid'][:16], 'S/N %.1f' % m['sn'], 'miss E %+.3f N %+.3f' % ((m['ra'] - ra[0]) * np.cos(np.radians(de[0])) * 3600, (m['dec'] - de[0]) * 3600), 'pred err', np.round(np.sqrt(np.linalg.eigvalsh(C[0])), 3), 'meas err', np.round(m['rms'], 3), 'width %.2f' % m['width'])
