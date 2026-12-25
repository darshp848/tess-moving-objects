"""Orbit through ground places alone (no TESS place): shared by e_decam_only.py and f_decam_raw.py."""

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
