"""Isolated tracklets near our paths, all years. itf_near.py ORBITS.json POSITIONS.json GROUND.json ITF.npz OUT.json
Listed: within 3 arcmin + 5 S of our place (S = 3 x long axis of the 1-sigma error); flagged: motion like ours (spans over 0.02 d: within 20% or 3"/h; shorter: only noted).
Controls: A6 and A7 (their ground orbits) must give C1M76NP, C1M26YP, LA10352; planted tracklets on our own path; 100 moved paths for chance."""
import sys, json, numpy as np, core, screen_pos as sp, ours
O = json.load(open(sys.argv[1])); A = json.load(open(sys.argv[2])); G = json.load(open(sys.argv[3])); L = sp.load(sys.argv[4]); res = {}; rng = np.random.default_rng(11); T = L['jd'][L['s']]
for k in ('A6', 'A7'):
    X = np.array(G[k]['state']); t = G[k]['epoch']; t0 = float(np.round(t - core.TG) + core.TG)          # exact move to the whole-day grid: iterate the starting state
    Y = np.r_[X[:3] + (t0 - t) * X[3:], X[3:]]
    for _ in range(4): Y = Y + X - core.prop(Y[:3], Y[3:], t0, np.array([t]), core.P, core.MASS)[0]
    O[k] = dict(state=Y.tolist(), epoch=t0)
def listed(pre, L, base, a=0., b=0.):
    X, t0, U, S = pre; test = S < 1; lim = np.where(test[:-1] & test[1:], (2 * np.sin(np.radians(np.maximum(S[:-1], S[1:]) * 5 + base + .012) / 2))**2, -1.); W = sp.moved(U, a, b) if a or b else U
    out, c = sp.near(L['k'], L['f'], L['V'], W, lim, 200000); assert c.max() < 200000; R = []
    for i in out[out >= 0]:
        s = max(S[L['k'][i]], S[L['k'][i] + 1]); ok, r = sp.exact(L, i, X, t0, s, a, b); r['within_strict_30arcsec'] = ok; lim_ = base * 3600 + 5 * s * 3600
        if r['sep'] > lim_: continue
        r['motion_like_ours'] = None if r['dv'] is None else bool(r['dv'] <= max(3, .2 * r['v'])); R.append(r)
    return sorted(R, key=lambda r: r['sep'])
for k in ('A19', 'A32', 'A5', 'A24', 'A6', 'A7'):
    if k not in O: continue
    pre = sp.prep(O[k]); X, t0, U, S = pre; z = {}; F = listed(pre, L, .05); z['within_3arcmin_all_years'] = F; W = listed(pre, L, .5); z['nearest_all_years'] = W[:3]
    z['S_arcsec'] = {str(y): round(float(S[int(((y - 2000) * 365.25 + 2451544.5 - sp.T0) / 2)] * 3600), 2) for y in (1960, 1980, 1990, 2000, 2005, 2010, 2015, 2020, 2026)}; z['days_not_testable'] = int((S >= 1).sum() * 2)
    c = []; 
    for q in range(100): r, h = np.radians(rng.uniform(.2, 3)), rng.uniform(0, 2 * np.pi); f = listed(pre, L, .05, r * np.cos(h), r * np.sin(h)); c.append((len(f), sum(x['motion_like_ours'] is not False for x in f)))
    z['moved_paths'] = dict(copies=100, within_3arcmin_per_copy=float(np.mean([x[0] for x in c])), of_these_motion_like_or_unknown=float(np.mean([x[1] for x in c])))
    if k in A:
        D = sorted({round(ours.iso(p['utc_mid']) * 2) / 2 for p in A[k]['positions']}); z['added_dates'] = {}
        dd = {p['utc_mid'][:10]: ours.iso(p['utc_mid']) for p in A[k]['positions']}
        for d, j in dd.items():
            m = np.flatnonzero(abs(T - j) <= 7); i = L['k'][m]; g = L['f'][m][:, None]; v = U[i] * (1 - g) + U[i + 1] * g; s = np.linalg.norm(v - L['V'][m], axis=1) * 180 / np.pi; o = np.argsort(s)[:3]
            z['added_dates'][d] = dict(tracklets_in_15_days_whole_sky=len(m), within_1deg=int((s < 1).sum()), within_3arcmin=[r for r in F if abs(r['jd'] - j) <= 7.6], nearest=[sp.exact(L, m[x], X, t0, 0., 0, 0)[1] for x in o])
        # planted: copies of real tracklets' times and stations near our dates, placed on our path with 0.3" noise, blind in the same search
        L2 = dict(L); pick = np.concatenate([rng.choice(np.flatnonzero((abs(T - j) <= 7) & (L['n'] >= 2) & (L['n'] < 9)), 5) for j in dd.values()] + [rng.choice(np.flatnonzero((T > 2447892) & (L['n'] >= 3) & (L['n'] < 9) & (S[np.clip(L['k'], 0, None)] < 1)), 20)]); L2['ra'], L2['dec'] = L['ra'].copy(), L['dec'].copy(); done = 0; ids = []
        for i in pick:
            q = slice(L['s'][i], L['s'][i] + L['n'][i]); ob, kn = sp.observer(L['jd'][q], L['stn'][q][0].tobytes().decode('latin1'), L['sat'][q])
            if not kn: continue
            Q = core.look(X, t0, core.utc2tdb(L['jd'][q]), ob, core.P, core.MASS); Q /= np.linalg.norm(Q, axis=1)[:, None]; Q = Q + rng.normal(0, .3 / core.AS, Q.shape); L2['ra'][q] = np.degrees(np.arctan2(Q[:, 1], Q[:, 0])) % 360; L2['dec'][q] = np.degrees(np.arcsin(Q[:, 2] / np.linalg.norm(Q, axis=1))); ids.append((L['key'][q][0].tobytes().decode('latin1').strip(), round(float(L['jd'][q].mean()), 5)))
        L2['V'] = core.unit(L2['ra'][L['s']], L2['dec'][L['s']]).astype('f4'); f = {(r['key'], r['jd']) for r in listed(pre, L2, .05) if r['motion_like_ours'] is not False and r['sep'] < 5}; ids = set(ids); z['planted'] = dict(planted=len(ids), found=len(ids & f))
    res[k] = z; json.dump(res, open(sys.argv[5], 'w'), indent=1)
    sh = lambda r: f"{r['key']} {r['date'][:10]} {r['stn']} n{r['n']} sep {r['sep']} dv {r['dv']}/{r['v']} mag {r['mag']}"
    print('==', k, 'S', z['S_arcsec'], z['moved_paths'], z.get('planted')); print('  3arcmin:', [sh(r) for r in F]); print('  nearest', [sh(r) for r in W[:3]])
    for d, x in z.get('added_dates', {}).items(): print('  ', d, x['tracklets_in_15_days_whole_sky'], x['within_1deg'], len(x['within_3arcmin']), [sh(r) for r in x['nearest'][:2]], flush=True)
