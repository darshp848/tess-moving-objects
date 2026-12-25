"""Improved orbits: old positions (ADES files) + added positions, and old alone. fit_new.py POSITIONS.json REPORT_DIR OUT.json"""
import sys, json, numpy as np, core, ours
from core import Set, unit
from scipy.stats import chi2
A = json.load(open(sys.argv[1])); D = sys.argv[2]; out = {}
def rec(S, k):
    fr, p, c, ok, V = ours.solve(S); X = core.tostate(p, fr.F, fr.o0); n = 2 * len(S.t) - 6; e = core.off(p, S, fr); el = core.elements(X, fr.t0)
    out[k] = dict(positions=len(S.t), epoch=fr.t0, state=X.tolist(), p=p.tolist(), F=fr.F.tolist(), o0=fr.o0.tolist(), cov=V.tolist(), chi2=float(c), dof=n, chance=float(chi2.sf(c, n)), max_sigma=float(np.abs(e / S.sig).max()), converged=bool(ok), first=float(S.t.min()), last=float(S.t.max()), el={a: float(b) for a, b in el.items()}); print(k, len(S.t), 'chi2 %.1f/%d p %.3f max %.1f' % (c, n, out[k]['chance'], out[k]['max_sigma']), ok, {a: round(float(b), 3) for a, b in el.items()})
for k in ('A19', 'A32', 'A5', 'A24', 'A6', 'A7'):
    try: S, _ = ours.data(f'{D}/TMOA{int(k[1:]):02d}.psv')
    except FileNotFoundError: print('no file', k); continue
    if k in ('A6', 'A7'): rec(S, k); continue
    rec(S, k + '_old')
    if k not in A: continue
    P = A[k]['positions']; j = np.array([ours.iso(p['utc_mid']) for p in P]); N = Set(core.utc2tdb(j), np.array([core.ground(a, p['stn'])[0] for a, p in zip(j, P)]), unit(np.array([p['ra_deg'] for p in P]), np.array([p['dec_deg'] for p in P])), np.array([[p['rms_ra'], p['rms_dec']] for p in P])); rec(S + N, k)
json.dump(out, open(sys.argv[3], 'w'), indent=0)
