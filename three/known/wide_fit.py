"""Joint fits for everything the wide screen keeps among single-night lists, and the same for moved copies.  wide_fit.py ORBITS.json KEY POSITIONS.json OUT.json COPIES LIST.npz...
Each kept tracklet is joined with our data as in pairs.py: (2) rms at most 0.15 arcsec above a straight line, (3) ours within 3.5 sigma and chance 0.001. Copies: all curves moved by 0.2 to 3 deg; what a moved curve keeps is carried back by
the same shift (its offsets from the path are kept) and gets the same fit. So a pass of a copy is chance."""
import sys, json, numpy as np, core, screen_pos as sp, wide
from core import Set, Frame, fit, off, unit
from mine import data
from scipy.stats import chi2
key = sys.argv[2]; o = json.load(open(sys.argv[1]))[key]; A, cam = data(key, json.load(open(sys.argv[3]))); n = int(sys.argv[5]); C = wide.curves(o, A); O, F, o0, ep, U, ac = C[:6]; rng = np.random.default_rng(11); fr = Frame(A); res = {}; m = len(A.t); lim = np.radians((90 + 3 * np.maximum(ac[:-1], ac[1:])) / 3600)
def tang(D): E = np.stack([-D[:, 1], D[:, 0], 0 * D[:, 0]], 1); E /= np.linalg.norm(E, axis=1)[:, None]; return E, np.cross(D, E)
def joint(L, i, x, a, b):
    s = slice(L['s'][i], L['s'][i] + L['n'][i]); jd = L['jd'][s]; st = L['stn'][s][0].tobytes().decode('latin1'); ob = np.array([sp.observer(jd[[q]], st, L['sat'][s][q])[0][0] for q in range(len(jd))]); t = core.utc2tdb(jd); u = unit(L['ra'][s], L['dec'][s]); X = core.tostate(wide.orbit_at(O, x), F, o0)
    if a or b: D = core.look(X, ep, t, ob, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; M = sp.moved(D, a, b); E, N = tang(M); e1, n1 = ((u - M) * E).sum(1), ((u - M) * N).sum(1); E, N = tang(D); u = D + e1[:, None] * E + n1[:, None] * N; u /= np.linalg.norm(u, axis=1)[:, None]
    G = Set(t, ob, u, np.where(jd < 2449718, 2., .5)); c = u.mean(0); c /= np.linalg.norm(c); q = u @ core.frame(c).T; q = q[:, :2] / q[:, 2:] * core.AS; B = np.stack([np.ones(len(t)), t - t.mean()], 1)[:, :1 if len(t) < 3 else 2]; ra = float(np.sqrt(np.mean((q - B @ np.linalg.lstsq(B, q, rcond=None)[0])**2)))
    S = A + G; r = fit(S, [fr.par(X, ep)], fr, 200); e = off(r[0], S, fr); c2 = float(((e[:m] / A.sig)**2).sum()); ch = float(chi2.sf(c2, 2 * m - 6)); ms = float(np.abs(e[:m] / A.sig).max()); rj = float(np.sqrt(np.mean(e[m:]**2))); el = core.elements(core.tostate(r[0], fr.F, fr.o0), fr.t0)
    return dict(rms_alone=round(ra, 3), rms_joint=round(rj, 3), ours_max_sigma=round(ms, 2), ours_chance=ch, converged=bool(r[2]), passes=bool(rj - ra <= .15 and ms <= 3.5 and ch >= .001 and r[2]), el={k: round(float(el[k]), 3) for k in ('a', 'e', 'i', 'q')})
def keep(L, a, b):
    if a or b: c0 = U[wide.NS // 2]; W = U + sp.moved(c0, a, b) - c0; W /= np.linalg.norm(W, axis=2)[:, :, None]
    else: W = U
    out, at, ds, c = wide.near(L['k'], L['f'], L['V'], W, lim, 100000); z = out >= 0; R = []
    for i, x in zip(out[z], at[z]):
        ok, r = wide.check(L, i, x, C, a, b)
        if ok: R.append({**r, **joint(L, i, x, a, b)})
    return R
for f in sys.argv[6:]:
    L = sp.load(f); nm = f.split('/')[-1][:-4]; R = keep(L, 0, 0); P = []
    for q in range(n): r_, h = np.radians(rng.uniform(.2, 3)), rng.uniform(0, 2 * np.pi); K = keep(L, r_ * np.cos(h), r_ * np.sin(h)); P.append((len(K), sum(k['passes'] for k in K), sum(k['passes'] and k['n'] >= 3 for k in K), sum(k['passes'] and k['n'] >= 3 and k['jd'] > 2458484.5 and k['jd'] < 2460310.5 for k in K)))
    P = np.array(P); g = [r for r in R if r['passes']]; res[nm] = dict(kept=len(R), passes=g, not_converged=sum(not r['converged'] for r in R), passes_3_positions=sum(r['n'] >= 3 for r in g), copies=n, per_copy=dict(zip(('kept', 'passes', 'passes_3_positions', 'passes_3_positions_2019_to_2023'), P.mean(0).tolist())) if n else None, copies_with_as_many_passes=int((P[:, 1] >= len(g)).sum()) if n else None)
    print(key, nm, 'kept', len(R), 'pass', len(g), 'with 3 positions', res[nm]['passes_3_positions'], 'not converged', res[nm]['not_converged'], '| per copy', P.mean(0).round(2) if n else None, flush=True); [print('  ', {k: r[k] for k in ('key', 'date', 'stn', 'n', 'sep', 'sigma_along', 'dv', 'v', 'mag', 'rms_alone', 'rms_joint', 'ours_max_sigma', 'el')}) for r in g]
json.dump({key: res}, open(sys.argv[4], 'w'), indent=0)
