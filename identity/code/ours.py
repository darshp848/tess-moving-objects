"""One orbit for each of our objects, from the positions in the report files alone, with covariance -> identity/data/ours.json.  ours.py REPORT_DIR"""
import sys, json, datetime as dt, numpy as np, core
from pathlib import Path
from core import Set, Frame, fit, off, ranging, unit
iso = lambda s: 2440587.5 + dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() / 86400
def psv(f):
    R = []; h = None
    for l in open(f, encoding='utf8'):
        if l[0] in '#!' or not l.strip(): continue
        q = [x.strip() for x in l.rstrip('\n').split('|')]
        if 'obsTime' in q: h = q; continue
        R.append(dict(zip(h, q)))
    return R
def data(f):
    R = psv(f); j = np.array([iso(r['obsTime']) for r in R]); o = np.array([core.ground(a, r['stn'])[0] for a, r in zip(j, R)]); return Set(core.utc2tdb(j), o, unit(np.array([float(r['ra']) for r in R]), np.array([float(r['dec']) for r in R])), np.array([[float(r['rmsRA']), float(r['rmsDec'])] for r in R])), j
def cov(p, S, fr):
    r0 = core.resid(p, fr.F, fr.o0, fr.t0, *S.args()); J = np.empty((len(r0), 6))
    for k in range(6):
        a, b = p.copy(), p.copy(); a[k] += core.ST[k]; b[k] -= core.ST[k]; J[:, k] = (core.resid(a, fr.F, fr.o0, fr.t0, *S.args()) - core.resid(b, fr.F, fr.o0, fr.t0, *S.args())) / 2 / core.ST[k]
    s = np.linalg.norm(J, axis=0); return np.linalg.inv(J.T @ J / np.outer(s, s)) / np.outer(s, s)
def solve(S): fr = Frame(S); p, c, ok = fit(S, ranging(S, fr), fr, 200); p, c, ok = fit(S, [p], fr, 200); return fr, p, c, ok, cov(p, S, fr)
if __name__ == '__main__':
    D = Path(sys.argv[1]); out = {}; ref = json.load(open(sys.argv[2]))['objects']
    from scipy.stats import chi2
    for k in (19, 24, 27, 32, 14, 2, 5, 13, 11, 1):
        f = D / ('signal3_positions.psv' if k == 1 else f'mpc-final/TMOA{k:02d}.psv'); S, j = data(f); fr, p, c, ok, V = solve(S); X = core.tostate(p, fr.F, fr.o0); el = core.elements(X, fr.t0); n = 2 * len(j) - 6; e = off(p, S, fr)
        d = dict(positions=len(j), first=float(j.min()), last=float(j.max()), epoch=fr.t0, state=X.tolist(), p=p.tolist(), F=fr.F.tolist(), o0=fr.o0.tolist(), cov=V.tolist(), chi2=float(c), dof=n, chance=float(chi2.sf(c, n)), max_sigma=float(np.abs(e / S.sig).max()), converged=bool(ok), el={a: float(b) for a, b in el.items()}); out[f'A{k}'] = d; print(f'A{k}', len(j), 'chi2 %.2f' % c, 'converged', ok, {a: round(float(b), 4) for a, b in el.items()}, end=' ')
        r = ref.get(f'TMOA{k:02d}')
        if r:
            t = core.utc2tdb([2461437.5]); D1 = core.look(X, fr.t0, t, core.earth(t), core.P, core.MASS)[0]; D1 /= np.linalg.norm(D1); w = r['place_2027_02_01']; print('| reference chi2', r['splits']['chi2'], 'a', r['splits']['a_au'], '+-', r['splits']['sigma']['a_au'], '| 2027 place differs %.3f" (sigma %.2f)' % (np.linalg.norm(D1 - unit(w['ra_deg'], w['dec_deg'])) * core.AS, w['err_long_axis_arcsec']))
        else: print()
    (Path(__file__).parent.parent / 'data').mkdir(exist_ok=True); json.dump(out, open(Path(__file__).parent.parent / 'data/ours.json', 'w'), indent=0)
