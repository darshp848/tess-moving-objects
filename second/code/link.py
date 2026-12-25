"""Orbit fits, nights left out, and the main test (how far can a group of nights be moved). link.py A11|A14 -> second/orbit_<obj>.json"""
import sys, json, numpy as np; from orbit import *; from scipy.stats import chi2 as X2
OB = sys.argv[1]; R = 'assistant/report/mpc-final/'; CUT = 11.8; pr = json.load(open('second/predicted.json'))[OB]; X0, EP = np.array(pr['state']), pr['epoch']
P = []
for l in open(R + f'TMO{OB}.psv'):
    q = l.rstrip('\n').split('|')
    if len(q) > 10 and q[1].startswith('TMO'): P.append(dict(image=q[2], stn=q[4], utc=q[5], ra=float(q[6]), dec=float(q[7]), s=[float(q[8]), float(q[9])], kind='reported'))
for q in json.load(open('second/positions.json'))['positions']:
    if q['object'] == OB: P.append(dict(image=q['image'], stn=q['stn'], utc=q['utc_mid'], ra=q['ra_deg'], dec=q['dec_deg'], s=[q['rms_ra'], q['rms_dec']], kind=q['label']))
P.sort(key=lambda p: p['utc']); JD, O = observer([p['utc'] for p in P], [p['stn'] for p in P]); RA, DE = (np.array([p[k] for p in P]) for k in ('ra', 'dec')); SG = np.array([p['s'] for p in P]); K_ = np.array([p['kind'] for p in P]); NI = np.array([p['utc'][:10] + ' ' + p['stn'] for p in P]); YR = np.array([int(p['utc'][:4]) + (int(p['utc'][5:7]) - .5) / 12 for p in P])
def ev(x, k):
    T = sky(np.vstack([x] + [x + SC * (np.arange(6) == j) for j in range(6)]), EP, JD[k], O[k]); r = diff(RA[k], DE[k], T[0, :, 0], T[0, :, 1]); J = np.array([diff(T[j, :, 0], T[j, :, 1], T[0, :, 0], T[0, :, 1]) for j in range(1, 7)]); return r, (J / SG[k]).reshape(6, -1).T
def solve(k, mv=None, fixed=None, x=X0, s=(0., 0.), nit=25):
    """least squares for the orbit and, if mv (mask of the moved group) is given and fixed is None, its shift; residual = measured + shift - orbit"""
    k = np.asarray(k); x = np.array(x, float); s = np.array(s if fixed is None else fixed, float); m = np.zeros(k.sum(), bool) if mv is None else mv[k]; free = mv is not None and fixed is None; lam = 1e-16; B = np.zeros((2 * k.sum(), 2))
    if mv is not None:
        for c in (0, 1): B[2 * np.where(m)[0] + c, c] = -1 / SG[k][m][:, c]
    f = lambda x, s: (lambda r, A: (r + np.outer(m, s), A))(*ev(x, k)); r, A = f(x, s); c = ((r / SG[k])**2).sum()
    for _ in range(nit):
        F = np.hstack([A, B]) if free else A; n = np.sqrt((F * F).sum(0)); U, w, V = np.linalg.svd(F / n, full_matrices=False); p = V.T @ (w / (w * w + lam) * (U.T @ (r / SG[k]).ravel())) / n; x1 = x + p[:6] * SC; s1 = s + p[6:] if free else s; r1, A1 = f(x1, s1); c1 = ((r1 / SG[k])**2).sum()
        if c1 <= c + 1e-9: d = c - c1; x, s, r, A, c = x1, s1, r1, A1, c1; lam = max(lam / 100, 1e-20)
        else: d = 1; lam = max(lam * 100, 1e-16)
        if d < 1e-3 or lam > 1e2: break
    F = np.hstack([A, B]) if free else A; n = np.sqrt((F * F).sum(0)); U, w, V = np.linalg.svd(F / n, full_matrices=False); C = (V.T / w**2) @ V / np.outer(n, n); return dict(x=x, s=s, chi2=float(c), r=r, C=C, cov=C[:6, :6] * np.outer(SC, SC))
def region(k, mv):
    """set of shifts with chi2 at most CUT above the best. Linear ellipse, then the true chi2 at the ends of both axes and at zero shift."""
    z = solve(k, mv); c0 = solve(k)['chi2']; Cs = z['C'][6:, 6:]; w, V = np.linalg.eigh(Cs); o = dict(best_shift=z['s'].round(3).tolist(), chi2_best=round(z['chi2'], 2), chi2_no_shift=round(c0, 2), zero_inside=bool(c0 - z['chi2'] <= CUT), numbers=int(2 * k.sum()), moved=int((k & mv).sum()))
    ax = []
    for j in (1, 0):
        L = float(np.sqrt(CUT * w[j])); e = [round(solve(k, mv, fixed=z['s'] + sg * L * V[:, j], x=z['x'] + sg * L * SC * (z['C'][:6, 6:] @ np.linalg.solve(Cs, V[:, j])))['chi2'] - z['chi2'], 2) for sg in (1, -1)] if L < 7200 and j else None
        ax.append(dict(half_length=round(L, 3), true_chi2_excess_at_both_ends=e, pa_east_of_north=round(float(np.degrees(np.arctan2(V[0, j], V[1, j])) % 180), 1)))
    o['long'], o['short'] = ax; return o
new = np.isin(K_, ['seen', 'weak']); old = K_ == 'reported'; seen = K_ == 'seen'; bad = K_ == 'fails rules'; split = 2015.; late = YR > split; early = ~late; out = dict(object=OB, epoch_jd_tdb=EP, status='made by an AI program; no astronomer has checked it; nothing was sent to anyone')
def full(k, name):
    z = solve(k); n = 2 * k.sum(); p = float(X2.sf(z['chi2'], n - 6)); E = elerr(z['x'], z['cov'], EP, 200); E = {a: [round(float(b), 6), float('%.2g' % c)] for a, (b, c) in E.items()}
    print('\n==', OB, name, 'chi2 %.1f for %d numbers, 6 parameters, chance %.3f, rms %.3f' % (z['chi2'], n, p, np.sqrt((z['r']**2).mean())), E); return z, dict(chi2=round(z['chi2'], 2), numbers=int(n), chance=round(p, 4), rms=round(float(np.sqrt((z['r']**2).mean())), 4), elements_heliocentric_J2000=E, state=z['x'].tolist(), cov=z['cov'].tolist())
if __name__ == '__main__':
    A = old | new; z, out['fit_all_used'] = full(A, 'reported + new (seen, weak)'); out['fit_reported_only'] = full(old, 'reported only')[1]; out['fit_with_failed_images'] = full(A | bad, 'with the images that fail a rule')[1]; T, U = predict(z['x'], z['cov'], EP, JD, O); r = diff(RA, DE, T[:, 0], T[:, 1]); out['residuals'] = []
    for i, p in enumerate(P):
        out['residuals'].append(dict(image=p['image'], utc=p['utc'], stn=p['stn'], kind=p['kind'], res=r[i].round(3).tolist(), sigma=(r[i] / SG[i]).round(2).tolist()))
        if p['kind'] != 'reported' or OB == 'A11': print('  ', p['utc'][:10], p['stn'], '%-11s' % p['kind'], p['image'][-34:], r[i].round(3), (r[i] / SG[i]).round(1))
    out['nights_left_out'] = []
    for n in dict.fromkeys(NI.tolist()):
        m = NI == n; k = A & ~m
        if not (A & m).any(): m2 = m; k = A
        y = solve(k, x=z['x']); T, U = predict(y['x'], y['cov'], EP, JD[m], O[m]); d = diff(RA[m], DE[m], T[:, 0], T[:, 1]); W = 1 / SG[m]**2; dm = (d * W).sum(0) / W.sum(0); Cv = U[len(U) // 2] + np.diag(1 / W.sum(0)); q = float(dm @ np.linalg.solve(Cv, dm)); w, V = np.linalg.eigh(U[0]); a = dict(night=n, kinds=sorted(set(K_[m].tolist())), images=int(m.sum()), miss=dm.round(3).tolist(), prediction_error=np.sqrt(np.diag(U[0])).round(3).tolist(), chance=round(float(X2.sf(q, 2)), 4)); out['nights_left_out'].append(a); print('  left out', a)
    sets = {'reported only': old, 'reported + new': A, 'reported + seen only': old | seen, 'reported + new + failed images': A | bad}; mains = {}
    for n in dict.fromkeys(NI[new].tolist()): sets['reported + new, without ' + n] = A & ~(NI == n)
    for n in dict.fromkeys(NI[new].tolist()): sets['reported + seen only, without ' + n] = (old | seen) & ~(NI == n)
    print('\nMAIN TEST early (before 2015) moved against late:')
    from multiprocessing import Pool
    G = {'2010': (2010, 2010.99), '2011': (2011, 2011.99), 'early 2012': (2012, 2012.3), 'Dec 2012': (2012.9, 2012.99), '2014': (2014, 2014.99), '2016': (2016, 2016.5), '2017': (2017, 2017.99), '2018': (2018, 2018.99), '2023': (2023, 2024)} if OB == 'A11' else {'2009': (2009, 2009.99), '2012': (2012, 2012.99), '2013': (2013, 2013.99), '2018': (2018, 2018.99), '2020 to 2021': (2020, 2021.99)}
    jobs = [(k, early) for k in sets.values()] + [(A, (YR >= a) & (YR <= b)) for a, b in G.values()]
    with Pool(4) as p: Q = p.starmap(region, jobs, chunksize=1)
    show = lambda n, q: print('  %-52s long %.3f (chi2 at ends +%s) pa %.0f short %.3f best %s chi2 %.1f -> %.1f zero inside %s' % (n, q['long']['half_length'], q['long']['true_chi2_excess_at_both_ends'], q['long']['pa_east_of_north'], q['short']['half_length'], q['best_shift'], q['chi2_no_shift'], q['chi2_best'], q['zero_inside']))
    for n, q in zip(sets, Q): mains[n] = q; show(n, q)
    out['main_test_early_against_late'] = mains; out['one_group_moved'] = {}; print('one group moved against all others:')
    for n, q in zip(G, Q[len(sets):]): out['one_group_moved'][n] = q; show(n, q)
    print('one side predicts the other:'); out['side_predicts_side'] = []
    for a, b, n in ((early, late, 'early alone predicts late'), (late, early, 'late alone predicts early')):
        y = solve(A & a, x=z['x']); kb = A & b; T, U = predict(y['x'], y['cov'], EP, JD[kb], O[kb]); d = diff(RA[kb], DE[kb], T[:, 0], T[:, 1])
        for i in (0, len(d) // 2, len(d) - 1): w, V = np.linalg.eigh(U[i]); q = dict(what=n, night=str(NI[kb][i]), miss=d[i].round(2).tolist(), ellipse=np.sqrt(w[::-1]).round(3).tolist()); out['side_predicts_side'].append(q); print('  ', q)
    json.dump(out, open(f'second/orbit_{OB}.json', 'w'), indent=1)
