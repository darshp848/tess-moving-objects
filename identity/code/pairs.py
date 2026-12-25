"""Joint fits of RULES.md for every pair the position screen kept. pairs.py OURS.json SCREEN.json... OUT.json REPORT_DIR LIST_DIR  (the lists as npz)
One orbit for our positions and all published positions of that name; weights 0.5 arcsec (2 before 1995)."""
import sys, json, warnings, numpy as np, core, screen_pos as sp, ours
from core import Set, Frame, fit, off, ranging, unit
from scipy.stats import chi2; from concurrent.futures import ProcessPoolExecutor
O = json.load(open(sys.argv[1])); outf, D, W = sys.argv[-3:]; Z = {}
def lst(nm):
    if nm not in Z: L = sp.load(f'{W}/{nm}.npz'); L['K'] = None if 'names' in L else np.char.strip(np.ascontiguousarray(L['key'][L['s']]).view('S12').ravel()); Z[nm] = L
    return Z[nm]
def theirs(nm, key, jd):
    """All positions of a designated object or named candidate; one tracklet of the isolated file."""
    L = lst(nm); i = np.flatnonzero(L['nid'] == list(L['names']).index(key)) if L['K'] is None else np.flatnonzero(L['K'] == key.encode()); T = L['jd'][L['s'][i]]
    if nm == 'itf': i = i[[abs(T - jd).argmin()]]
    x = np.concatenate([np.arange(L['s'][k], L['s'][k] + L['n'][k]) for k in i]); o = []; ok = []
    for j in x: a, known = sp.observer(L['jd'][[j]], L['stn'][j].tobytes().decode('latin1'), L['sat'][[j]]); o.append(a[0]); ok.append(known)
    ok = np.array(ok); y = x[ok]; return (Set(core.utc2tdb(L['jd'][y]), np.array(o)[ok], unit(L['ra'][y], L['dec'][y]), np.where(L['jd'][y] < 2449718, 2., .5)) if ok.any() else None), int((~ok).sum())
rms = lambda e: float(np.sqrt(np.mean(e**2)))
def pair(a):
    k, nm, key, jd, sep = a
    try:
        A, _ = ours.data(D + ('/signal3_positions.psv' if k == 'A1' else f'/mpc-final/TMOA{int(k[1:]):02d}.psv')); G, skip = theirs(nm, key, jd); R = dict(ours=k, list=nm, name=key, screen_sep=sep, station_unknown=skip)
        if G is None: return {**R, 'verdict': 'NOT DECIDED', 'why': 'station without coordinates'}
        n = len(G.t); arc = float(np.ptp(G.t)); one = arc < .6; X = np.array(O[k]['state']); t0 = O[k]['epoch']
        if n > 60: j = np.unique(np.linspace(0, n - 1, 60).round().astype(int)); G = G.pick(j); R['thinned_from'] = n
        far = np.hypot(*off(O[k]['p'], G, type('f', (), dict(F=np.array(O[k]['F']), o0=np.array(O[k]['o0']), t0=t0))).T) if n else None; R.update(n=n, arc_days=round(arc, 3), our_orbit_misses_by=[round(float(v), 1) for v in (far.min(), np.median(far), far.max())])
        if one:
            M = np.stack([np.ones(len(G.t)), G.t - G.t.mean()], 1)[:, :1 if len(G.t) < 3 else 2]; c = G.u.mean(0); c /= np.linalg.norm(c); F = core.frame(c); q = G.u @ F.T; q = q[:, :2] / q[:, 2:] * core.AS; ra = rms(q - M @ np.linalg.lstsq(M, q, rcond=None)[0]); starts = []
        else:
            fr = Frame(G); al = fit(G, ranging(G, fr) + [fr.par(X, t0)], fr, 100); e = np.hypot(*off(al[0], G, fr).T); bad = (e > .5) & (e > 3 * np.sqrt(np.mean(e**2)))
            if bad.any() and (~bad).sum() >= 3: G = G.pick(~bad); al = fit(G, [al[0]] + ranging(G, fr), fr, 100); R['left_out'] = int(bad.sum())
            ra = rms(off(al[0], G, fr)); starts = [core.tostate(al[0], fr.F, fr.o0)]; R['conv_alone'] = bool(al[2]); R['el_alone'] = {a: round(float(b), 3) for a, b in core.elements(starts[0], fr.t0).items()}; st0 = fr.t0
        S = A + G; f2 = Frame(A); s = [f2.par(X, t0)] + ranging(S, f2) + [f2.par(x, st0) for x in starts]; jt = fit(S, s, f2, 300); jt = fit(S, [jt[0]], f2, 300); m = len(A.t); e = off(jt[0], S, f2); c2 = float(((e[:m] / A.sig)**2).sum()); ms = float(np.abs(e[:m] / A.sig).max()); rj = rms(e[m:]); ch = float(chi2.sf(c2, 2 * m - 6))
        R.update(rms_alone=round(ra, 3), rms_joint=round(rj, 3), ours_max_sigma=round(ms, 2), ours_chance=ch, ours_rms_arcsec=round(rms(e[:m]), 3), chi2=float(jt[1]), converged=bool(jt[2]), el={a: round(float(b), 3) for a, b in core.elements(core.tostate(jt[0], f2.F, f2.o0), f2.t0).items()})
        good = rj - ra <= .15 and ms <= 3.5 and ch >= .001; R['verdict'] = 'PASSES 2+3' if good and jt[2] else 'NOT DECIDED' if good or not jt[2] else 'DIFFERENT'
        if n < 3 and good: R['verdict'] = 'NOT DECIDED'; R['why'] = 'fewer than 3 positions'
        if not jt[2]: R['why'] = 'no convergence'
        return R
    except Exception as x: return dict(ours=k, list=nm, name=key, verdict='NOT DECIDED', why='error ' + repr(x)[:200])
if __name__ == '__main__':
    J = {}
    for f in sys.argv[2:-3]:
        for k, r in json.load(open(f)).items():
            for nm, l in r['lists'].items():
                for x in l['kept']: J.setdefault((k, nm, x['key'], round(x['jd'], 1) if nm == 'itf' else 0), (k, nm, x['key'], x['jd'], x['sep']))
    P = list(J.values()); print(len(P), 'pairs')
    for q in {p[1] for p in P}: lst(q)
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(pair, P))
    json.dump(R, open(outf, 'w'), indent=0)
    from collections import Counter; print(Counter((r['ours'], r['verdict']) for r in R))
    for r in R:
        if r['verdict'] != 'DIFFERENT': print(json.dumps(r))
