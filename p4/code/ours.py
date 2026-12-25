"""Orbit of A33, A34, A35 from positions (three/positions.json layout), with covariance.  ours.py POSITIONS.json OUT.json
G = ground alone. T = ground plus the nine TESS track points at 30 arcsec each (10 arcsec per axis for all nine together, as in open/RULES.md).
Error region uses G for A33 and A35, T for A34 (its images span 8 days)."""
import sys, os, json, datetime as dt, numpy as np, core
from core import Set, Frame, fit, off, ranging, unit
from scipy.stats import chi2
iso = lambda s: 2440587.5 + dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() / 86400
SIG = dict(A33='C17', A34='C73', A35='C76'); HERE = os.path.dirname(os.path.abspath(__file__))
def ground(R): j = np.array([iso(r['utc_mid']) for r in R]); return Set(core.utc2tdb(j), np.array([core.ground(a, r['stn'])[0] for a, r in zip(j, R)]), unit(np.array([r['ra_deg'] for r in R]), np.array([r['dec_deg'] for r in R])), np.array([[r['rms_ra'], r['rms_dec']] for r in R]))
def tess(name, sig=30.):
    T = {o['no']: o for o in json.load(open(HERE + '/tracks3.json'))}[SIG[name]]['track']; t = np.array(T['btjd']) + 2457000; return Set(t, core.tess(t), unit(np.array(T['ra']), np.array(T['dec'])), np.full((len(t), 2), sig))
def cov(p, S, fr):
    J = np.empty((2 * len(S.t), 6))
    for k in range(6):
        a, b = p.copy(), p.copy(); a[k] += core.ST[k]; b[k] -= core.ST[k]; J[:, k] = (core.resid(a, fr.F, fr.o0, fr.t0, *S.args()) - core.resid(b, fr.F, fr.o0, fr.t0, *S.args())) / 2 / core.ST[k]
    s = np.linalg.norm(J, axis=0); return np.linalg.inv(J.T @ J / np.outer(s, s)) / np.outer(s, s)
def solve(S, start=None, fr=None):
    fr = fr or Frame(S); st = ranging(S, fr, (3, 4, 5, 6, 7, 9, 14, 20, 28, 36)) if start is None else [start]; p, c, ok = fit(S, st, fr, 200); p, c, ok = fit(S, [p], fr, 200); return fr, p, c, ok, cov(p, S, fr)
def pack(name, S, fr, p, c, ok, V, n):
    X = core.tostate(p, fr.F, fr.o0); dof = 2 * n - 6; e = off(p, S, fr)[:n]
    return dict(positions=n, first=float(S.t[:n].min()), last=float(S.t[:n].max()), epoch=fr.t0, state=X.tolist(), p=p.tolist(), F=fr.F.tolist(), o0=fr.o0.tolist(), cov=V.tolist(), chi2=float(c), dof=dof, chance=float(chi2.sf(c, dof)), max_sigma=float(np.abs(e / S.sig[:n]).max()), converged=bool(ok), el={a: float(b) for a, b in core.elements(X, fr.t0).items()}, res=e.round(3).tolist())
def place(o, jd_utc, stn=None):
    """ra, dec, sigma long, sigma short (arcsec), position angle of the long axis (deg, N through E), distance to observer, to the Sun."""
    t = core.utc2tdb(np.atleast_1d(jd_utc)); ob = core.earth(t) if stn is None else core.ground(np.atleast_1d(jd_utc), stn); p, F, o0, V = (np.array(o[k]) for k in ('p', 'F', 'o0', 'cov')); f = lambda q: core.look(core.tostate(q, F, o0), o['epoch'], t, ob, core.P, core.MASS)
    D = f(p); g = np.linalg.norm(D, axis=1); U = D / g[:, None]; E = np.stack([-U[:, 1], U[:, 0], 0 * U[:, 0]], 1); E /= np.linalg.norm(E, axis=1)[:, None]; N = np.cross(U, E); d = np.sqrt(np.diag(V)); w, v = np.linalg.eigh(V / np.outer(d, d)); A = v * np.sqrt(np.maximum(w, 0)) * d[:, None]; C = np.zeros((len(t), 2, 2)); L = []
    for k in range(6):
        h = [f(p + s * A[:, k]) for s in (.3, -.3)]; h = [x / np.linalg.norm(x, axis=1)[:, None] for x in h]; z = (h[0] - h[1]) / .6; q = np.stack([(z * E).sum(1), (z * N).sum(1)], 1) * core.AS; C += q[:, :, None] * q[:, None, :]
    w, v = np.linalg.eigh(C); sun = np.array([core.P[int(round(x - core.TG)), 0] for x in t]); r = np.linalg.norm(D + ob - sun, axis=1)
    return [dict(ra=float(np.degrees(np.arctan2(U[i, 1], U[i, 0])) % 360), dec=float(np.degrees(np.arcsin(U[i, 2]))), long=float(np.sqrt(w[i, 1])), short=float(np.sqrt(max(w[i, 0], 0))), pa=float(np.degrees(np.arctan2(v[i, 0, 1], v[i, 1, 1])) % 180), delta=float(g[i]), r=float(r[i])) for i in range(len(t))]
if __name__ == '__main__':
    J = json.load(open(sys.argv[1])); out = {}
    for k in ('A33', 'A34', 'A35'):
        R = J[k]['positions']; g = ground(R); n = len(R); res = {}
        for tag, S in (('G', g), ('T', g + tess(k))):
            fr = Frame(g); q = solve(S, None if tag == 'G' or k == 'A34' else np.array(res['G']['p']), fr); res[tag] = pack(k, S, *q, n); e = res[tag]
            print(k, tag, n, 'chi2 %.2f' % e['chi2'], 'conv', e['converged'], {a: round(b, 4) for a, b in e['el'].items()}, 'maxsig %.2f' % e['max_sigma'], flush=True)
            for y in (2000, 2008, 2011, 2014, 2017, 2019, 2021, 2023, 2026): q = place(e, 2451545 + (y - 2000) * 365.25 + 60)[0]; print('   ', y, '%.3f %.3f' % (q['ra'], q['dec']), '1sig %.2f x %.2f' % (q['long'], q['short']), 'pa %.0f r %.2f d %.2f' % (q['pa'], q['r'], q['delta']))
        out[k] = res['T' if k == 'A34' else 'G']; out[k + '_other'] = res['G' if k == 'A34' else 'T']
    json.dump(out, open(sys.argv[2], 'w'), indent=0)
