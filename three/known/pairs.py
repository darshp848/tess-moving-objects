"""Joint fits of RULES.md for every pair the position screen kept. pairs.py OURS.json SCREEN.json... OUT.json POSITIONS.json LIST_DIR  (the lists as npz; change for three-1: our places come from positions.json, for A34 with the TESS track at 30 arcsec a point)
Starts: our orbit, their listed orbit and 10 to 14 distances, at most 300 steps. If the listed orbit is over 5 deg from our images or another night is far from our place: only the two orbits, 60 steps.
One orbit for our positions and all published positions of that name; weights 0.5 arcsec (2 before 1995). --alone: the kept night of a designated object alone, as an isolated tracklet."""
import sys, os, time, json, warnings, numpy as np, core, screen_pos as sp
from mine import data
from core import Set, Frame, fit, off, ranging, unit
from scipy.stats import chi2; from concurrent.futures import ProcessPoolExecutor
ALONE = '--alone' in sys.argv; sys.argv = [a for a in sys.argv if a != '--alone']; O = json.load(open(sys.argv[1])); outf, D, W = sys.argv[-3:]; PJ = json.load(open(D)); Z = {}
def lst(nm):
    if nm not in Z: L = sp.load(f'{W}/{nm}.npz'); L['K'] = None if 'names' in L else np.char.strip(np.ascontiguousarray(L['key'][L['s']]).view('S12').ravel()); Z[nm] = L
    return Z[nm]
def theirs(nm, key, jd):
    """All positions of a designated object or named candidate; one tracklet of the isolated file."""
    L = lst(nm); i = np.flatnonzero(L['nid'] == list(L['names']).index(key)) if L['K'] is None else np.flatnonzero(L['K'] == key.encode()); T = L['jd'][L['s'][i]]
    if nm.endswith('itf') or ALONE: i = i[[abs(T - jd).argmin()]]
    x = np.concatenate([np.arange(L['s'][k], L['s'][k] + L['n'][k]) for k in i]); o = []; ok = []
    for j in x: a, known = sp.observer(L['jd'][[j]], L['stn'][j].tobytes().decode('latin1'), L['sat'][[j]]); o.append(a[0]); ok.append(known)
    ok = np.array(ok); y = x[ok]; return (Set(core.utc2tdb(L['jd'][y]), np.array(o)[ok], unit(L['ra'][y], L['dec'][y]), np.where(L['jd'][y] < 2449718, 2., .5)) if ok.any() else None), int((~ok).sum())
HAVE = {}
def listed(names):
    """Listed orbits (state on a grid day) of the designated objects among the pairs, as further starts. Packed name -> state, day."""
    import gzip, screen_orb as so; want = {n.strip() for n in names}; T = []
    for f in ('MPCORB.DAT.gz', 'DAILY.DAT'):
        for l in (gzip.open(core.DL / 'mpc' / f, 'rt', encoding='latin1') if f.endswith('gz') else open(core.DL / 'mpc' / f, encoding='latin1')):
            if len(l) > 200 and l[:7].strip() in want:
                try: e, a, n, ep = float(l[70:79]), float(l[92:103]), float(l[80:91]), so.ej(l[20:25]); T.append((l[:7].strip(), a * (1 - e), e, float(l[59:68]), float(l[48:57]), float(l[37:46]), ep - ((float(l[26:35]) + 180) % 360 - 180) / n, ep))
                except (ValueError, KeyError): pass
    for f in ('AllCometEls.txt', 'CometEls.txt'):
        for l in open(core.DL / 'mpc' / f, encoding='latin1'):
            n = l[:5].strip() if l[:4].strip() else l[5:12].strip()
            if n in want or l[:12].strip() in want:
                try: tp = so.J(l[14:18], l[19:21], l[22:29]); T.append((n if n in want else l[:12].strip(), float(l[30:39]), float(l[41:49]), float(l[71:79]), float(l[61:69]), float(l[51:59]), tp, so.J(l[81:85], l[85:87], l[87:89]) if l[81:89].strip() else tp))
                except ValueError: pass
    if not T: return {}
    V = np.array([t[1:] for t in T], float); q, e, i, om, w, tp, ep = V.T; _, X = so.places(q, e, *map(np.radians, (i, om, w)), tp, ep, np.full((len(T), 3), np.nan), np.zeros((len(T), 3, 3)), so.Q, core.P, core.MASS, core.TG); H = {}
    for t, x, d in zip(T, X, np.round(ep - core.TG) + core.TG):
        if np.isfinite(x).all(): H.setdefault(t[0], []).append((x, d))
    return H
PRE = {k: sp.prep(o) for k, o in O.items()}
rms = lambda e: float(np.sqrt(np.mean(e**2)))
def pair(a):
    k, nm, key, jd, sep = a
    try:
        b, _, night = k.partition('-'); A, cam = data(k if k in PJ else b, PJ)
        if night: k_ = np.abs(A.t - (float(np.datetime64(night).astype(int)) + 2440587.5)) > 1.; cam = int(k_[:cam].sum()); A = A.pick(k_)          # an orbit of leave_out.py: the same night left out here
        G, skip = theirs(nm, key, jd); R = dict(ours=k, list=nm, name=key, screen_sep=sep, station_unknown=skip)
        if G is None: return {**R, 'verdict': 'NOT DECIDED', 'why': 'station without coordinates'}
        n = len(G.t); arc = float(np.ptp(G.t)); one = arc < .6; X = np.array(O[k]['state']); t0 = O[k]['epoch']
        if n > 60: j = np.unique((np.linspace(0, n - 3, 20).round().astype(int)[:, None] + np.arange(3)).ravel()); G = G.pick(j); R['thinned_from'] = n
        T0 = core.look(X, t0, G.t, G.obs, core.P, core.MASS); T0 /= np.linalg.norm(T0, axis=1)[:, None]; far = 2 * np.degrees(np.arcsin(np.clip(np.linalg.norm(T0 - G.u, axis=1) / 2, 0, 1))); ps = PRE[k]; s_ = ps[3][np.clip(((G.t - sp.T0) / 2).astype(int), 0, len(sp.DAYS) - 1)]; test = (s_ < 1) & (G.t > sp.T0); out = test & (far > 10 * (30 / 3600 + 5 * s_)); ng = np.floor(G.t - .2); two = sum((ng[out] == q).sum() >= 2 for q in np.unique(ng[out]))
        R.update(n=n, arc_days=round(arc, 3), our_place_misses_by_deg=[round(float(v), 4) for v in (far.min(), np.median(far), far.max())], nights_far_outside=int(two))
        lm_ = 0.
        if HAVE.get(key):          # their listed orbit as it stands, carried to the dates of our images (no fit of ours in it)
            Q_ = [core.look(x, d, A.t[:cam], A.obs[:cam], core.P, core.MASS) for x, d in HAVE[key]]; R['listed_orbit_misses_our_images_deg'] = round(min(float(np.degrees(2 * np.arcsin(np.linalg.norm(q / np.linalg.norm(q, axis=1)[:, None] - A.u[:cam], axis=1) / 2)).min()) for q in Q_), 2); lm_ = R['listed_orbit_misses_our_images_deg']; R['listed_distance_au'] = round(float(np.linalg.norm(Q_[0][0])), 2)
        if one:
            M = np.stack([np.ones(len(G.t)), G.t - G.t.mean()], 1)[:, :1 if len(G.t) < 3 else 2]; c = G.u.mean(0); c /= np.linalg.norm(c); F = core.frame(c); q = G.u @ F.T; q = q[:, :2] / q[:, 2:] * core.AS; ra = rms(q - M @ np.linalg.lstsq(M, q, rcond=None)[0]); starts = []
        else:
            fr = Frame(G); th = [fr.par(x, d) for x, d in HAVE.get(key, [])]; al = fit(G, th, fr, 100) if th else None; wide_ = al is None or rms(off(al[0], G, fr)) > 3 and lm_ < 5; al = fit(G, ranging(G, fr, (1.5, 2.2, 3, 4.5, 6, 9, 14, 20, 28, 36, 44, 55, 80, 130)) + [fr.par(X, t0)] + th, fr, 40) if wide_ else al; e = np.hypot(*off(al[0], G, fr).T); bad = (e > .5) & (e > 3 * np.sqrt(np.mean(e**2)))
            if bad.any() and (~bad).sum() >= 3: G = G.pick(~bad); al = fit(G, [al[0]] + (ranging(G, fr) if wide_ else []) + th, fr, 100); R['left_out'] = int(bad.sum())
            ra = rms(off(al[0], G, fr)); R['listed_orbit_as_start'] = len(th); starts = [core.tostate(al[0], fr.F, fr.o0)]; R['conv_alone'] = bool(al[2]); R['el_alone'] = {a: round(float(b), 3) for a, b in core.elements(starts[0], fr.t0).items()}; st0 = fr.t0
        S = A + G; f2 = Frame(A); s = [f2.par(X, t0)] + (ranging(S, f2) if one or two < 1 and lm_ < 5 else []) + [f2.par(x, st0) for x in starts]; jt = fit(S, s, f2, 300 if one or two < 1 and lm_ < 5 else 60); jt = fit(S, [jt[0]], f2, 300 if one or two < 1 and lm_ < 5 else 60); m = len(A.t)
        if starts: D_ = core.look(starts[0], st0, A.t, A.obs, core.P, core.MASS); R['their_orbit_misses_our_places_deg'] = round(float(np.degrees(np.linalg.norm(D_ / np.linalg.norm(D_, axis=1)[:, None] - A.u, axis=1)[:cam].min())), 3)
        e = off(jt[0], S, f2); c2 = float(((e[:m] / A.sig)**2).sum()); ms = float(np.abs(e[:m] / A.sig).max()); rj = rms(e[m:]); ch = float(chi2.sf(c2, 2 * m - 6))
        R.update(rms_alone=round(ra, 3), rms_joint=round(rj, 3), ours_max_sigma=round(ms, 2), ours_chance=ch, ours_rms_arcsec=round(rms(e[:cam]), 3), chi2=float(jt[1]), converged=bool(jt[2]), el={a: round(float(b), 3) for a, b in core.elements(core.tostate(jt[0], f2.F, f2.o0), f2.t0).items()})
        good = rj - ra <= .15 and ms <= 3.5 and ch >= .001; R['verdict'] = 'PASSES 2+3' if good and jt[2] else 'NOT DECIDED' if good or not jt[2] else 'DIFFERENT'
        if n < 3 and good: R['verdict'] = 'NOT DECIDED'; R['why'] = 'fewer than 3 positions'
        if not one and ra > 3 and R['verdict'] != 'PASSES 2+3': R['verdict'] = 'NOT DECIDED'; jt = (*jt[:2], False)          # no orbit of ours even through their places alone: the fit says nothing
        if not jt[2]: R['why'] = 'no convergence'
        if R['verdict'] == 'NOT DECIDED' and not one and not nm.endswith('itf') and two >= 1: R['first_verdict'] = 'NOT DECIDED (' + R.get('why', '') + ')'; R['verdict'] = 'DIFFERENT'; R['why'] = 'by its own other positions'
        return R
    except Exception as x: return dict(ours=k, list=nm, name=key, verdict='NOT DECIDED', why='error ' + repr(x)[:200])
if __name__ == '__main__':
    J = {}
    for f in sys.argv[2:-3]:
        for k, r in json.load(open(f)).items():
            for nm, l in r['lists'].items():
                for x in l['kept']: J.setdefault((k, nm, x['key'], round(x['jd'], 1) if nm.endswith('itf') or ALONE else 0), (k, nm, x['key'], x['jd'], x['sep']))
    P = list(J.values()); print(len(P), 'pairs')
    for q in {p[1] for p in P}: lst(q)
    HAVE.update(listed({p[2] for p in P if p[1] in ('unn', 'cmt', 'new')}))
    with ProcessPoolExecutor(2) as ex:
        R = []; t_ = time.time()
        for r in ex.map(pair, P):
            R.append(r)
            if time.time() - t_ > 30: t_ = time.time(); print(len(R), 'of', len(P), file=sys.stderr, flush=True)
    json.dump(R, open(outf, 'w'), indent=0)
    from collections import Counter; print(Counter((r['ours'], r['verdict']) for r in R))
    for r in R:
        if r['verdict'] != 'DIFFERENT': print(json.dumps(r))
