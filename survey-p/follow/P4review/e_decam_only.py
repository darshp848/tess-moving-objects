"""Reviewer test: one orbit through the DECam places ALONE (2015, 2017 x3, 2024; single images of S/N 6 to 12). No TESS place and no Mt Lemmon place is used.
Then (a) each DECam place is left out and predicted from the others, (b) the cached Mt Lemmon maps are read at the exact places this orbit predicts,
(c) the TESS track is compared. Reads cached maps only; writes e_decam_only.json."""
import sys, pickle, json, glob
sys.path[:0] = ['/home/user/tess-moving-objects/survey-p']
from follow import *
from scipy.stats import chi2 as CH; from scipy.optimize import least_squares
P = json.load(open(out('P4') / 'cloud.json')); T = tess_set(P)
A = json.load(open(out('P4r3') / 'ground_all.json')) if (out('P4r3') / 'ground_all.json').exists() else None
J = json.load(open(out('P4r3') / 'places_b.json'))['ground']; Rb = json.load(open(out('P4r3') / 'result_b.json'))
D = [g for g in J if g['archive'] == 'DECAM' and g.get('image', '')[-1:] != 'g']
for im in Rb['images']:
    for h in im.get('hits', []): D.append(dict(archive='DECAM', jd=h['jd'], ra=h['ra'], dec=h['dec'], sig=h['sig'], sn=h['sn'], image=im['image']))
D.sort(key=lambda g: g['jd']); name = lambda g: Time(g['jd'], format='jd').iso[:10]
def fit(G, t0=P['t0']):
    S = ground_set(G); fr = core.Frame.__new__(core.Frame); fr.t0 = t0; fr.o0 = core.earth(np.array([fr.t0]))[0]; fr.F = core.frame(core.unit(np.array([G[-1]['ra']]), np.array([G[-1]['dec']]))[0]); k = int(round(fr.t0 - core.TG)); sun = core.P[k, 0]; sv = (core.P[k + 1, 0] - core.P[k - 1, 0]) / 2; w = 1 / S.sig[:, None]; sc = np.array([1e-5, 1e-5, 1e-6, 1e-6, .01, 1e-4]); best = None
    def fun(q):
        p = q * sc; p[4] = np.clip(p[4], 1 / 400, 1.); X = core.tostate(p, fr.F, fr.o0); v = ((X[3:] - sv) ** 2).sum() * np.linalg.norm(X[:3] - sun) / 2 / core.GM; return np.r_[(core.off(p, S, fr) * w).ravel(), 40 * max(0., v - .97)]
    st = core.ranging(S, fr, R=(5, 7, 10, 14, 19, 25, 32, 40, 50, 62, 78, 100)); st.sort(key=lambda p: (fun(p / sc) ** 2).sum())
    for p in st[:6]:
        r = least_squares(fun, p / sc, max_nfev=300, x_scale='jac')
        if best is None or 2 * r.cost < best[0]: best = 2 * r.cost, r.x * sc
    X = core.tostate(best[1], fr.F, fr.o0); el = core.elements(X, fr.t0); dof = 2 * len(G) - 6
    return dict(chi2=float(best[0]), dof=dof, p=float(CH.sf(best[0], dof)) if dof > 0 else None, el={k: round(float(v), 4) for k, v in el.items() if np.ndim(v) == 0}, res=core.off(best[1], S, fr).round(2).tolist(), par=best[1], fr=fr)
def miss(o, G):          # residual (as core.off gives it) of places G against orbit o, arcsec
    return core.off(o['par'], ground_set(G), o['fr']).round(2).tolist()
R = {}
o = fit(D); R['decam_only'] = dict(places=[(name(g), g.get('image', 'decam 1321786-S11-i'), g['sn']) for g in D], chi2=o['chi2'], free=o['dof'], p=o['p'], elements=o['el'], residuals=o['res']); print('DECam alone:', json.dumps(R['decam_only']))
R['leave_one_out'] = []
for i, g in enumerate(D):
    G = D[:i] + D[i + 1:]; q = fit(G); m = miss(q, [g])[0]; R['leave_one_out'].append(dict(left_out=name(g), chi2_others=round(q['chi2'], 2), miss_arcsec=m, a=q['el'].get('a'), e=q['el'].get('e'), i=q['el'].get('i'))); print('left out', R['leave_one_out'][-1])
q = fit([g for g in D if 2457900 < g['jd'] < 2460000] + [D[-1]]); R['2017_and_2024_predict_2015'] = miss(q, [D[0]])[0]; print('2017+2024 -> 2015 miss', R['2017_and_2024_predict_2015'])
# TESS against the DECam-only orbit
R['tess_miss_arcsec'] = core.off(o['par'], T, o['fr']).round(2).tolist(); print('TESS start, middle, end against DECam-only orbit:', R['tess_miss_arcsec'])
# Mt Lemmon maps read at the exact DECam-only place; sign of core.off found from the chain places
C = json.load(open(out('P4r2') / 'chain.json'))['ground']; rows = []; rg = np.random.default_rng(3)
for f in sorted(glob.glob(str(fi.W / 'nights' / 'P4r2_0_0_*'))) + sorted(glob.glob(str(fi.W / 'nights' / 'P4_0_0_g96*'))):
    n = pickle.load(open(f, 'rb'))
    if not isinstance(n, dict): continue
    c = dict(archive=n['archive'], jd=n['jd'], ra=n['ra'], dec=n['dec'], sig=1.); m = miss(o, [c])[0]      # centre of the map against the orbit
    row = dict(utc=n['utc'], depth5=n['depth5'], expected_sn_G22p5=round(float(5 * 10 ** (.4 * (n['depth5'] - 22.5))), 1)); z = n['z']; s = n['step']
    for sg in (1, -1):
        e, d = -sg * m[0], -sg * m[1]; i, j = int(round((e + 400) / s)), int(round((d + 400) / s)); row['pred_EN_sign%+d' % sg] = [round(e, 1), round(d, 1)]; row['z_sign%+d' % sg] = None if not (0 <= i < len(z) and 0 <= j < len(z)) or not np.isfinite(z[j, i]) else round(float(z[j, i]), 2)
    g = [q for q in C if abs(q['jd'] - n['jd']) < .3]
    if g: row['chain_place_minus_orbit'] = miss(o, [g[0]])[0]; row['chain_sn'] = round(g[0]['sn'], 2)
    rows.append(row); print(row)
R['mt_lemmon'] = rows
for sg in (1, -1):
    v = [(r['z_sign%+d' % sg], 10 ** (.4 * (r['depth5'] - 22))) for r in rows if r['z_sign%+d' % sg] is not None]; z = np.array([a for a, _ in v]); w = np.array([b for _, b in v]); R['sum_sign%+d' % sg] = dict(nights=len(z), positive=int((z > 0).sum()), mean_z=round(float(z.mean()), 2), weighted_sum_sn=round(float((z * w).sum() / np.sqrt((w ** 2).sum())), 2)); print('sign', sg, R['sum_sign%+d' % sg])
# the same reading at 2000 random places on each map: how often is the weighted sum as high?
for sg in (1, -1):
    K = 'z_sign%+d' % sg; use = [(r, pickle.load(open(f, 'rb'))) for r, f in zip(rows, [f for f in sorted(glob.glob(str(fi.W / 'nights' / 'P4r2_0_0_*'))) + sorted(glob.glob(str(fi.W / 'nights' / 'P4_0_0_g96*'))) if isinstance(pickle.load(open(f, 'rb')), dict)]) if r[K] is not None] if sg == 1 else use0
    if sg == 1: use0 = use
    if sg == -1: use = [(r, n) for r, n in use0 if r[K] is not None]
    w = np.array([10 ** (.4 * (r['depth5'] - 22)) for r, _ in use]); Z = []
    for r, n in use:
        z = n['z']; v = z[np.isfinite(z)]; Z.append(rg.choice(v, 20000))
    tot = (np.array(Z) * w[:, None]).sum(0) / np.sqrt((w ** 2).sum()); R['random_sum_sign%+d' % sg] = dict(sets=20000, max=round(float(tot.max()), 2), p99=round(float(np.percentile(tot, 99)), 2), sd=round(float(tot.std()), 2)); print('random sums, sign', sg, R['random_sum_sign%+d' % sg])
json.dump(R, open('/home/user/tess-moving-objects/survey-p/follow/P4review/e_decam_only.json', 'w'), indent=0, default=float)
