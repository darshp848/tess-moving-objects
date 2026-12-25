"""Orbit from the published places alone (all of them, 0.3 arcsec, planets included), then its place in the TESS sector compared with the track. The track is not used in the fit.
confirm.py KNOWNDIR TRACKS.json NAME=SIGNAL ...   Prints offsets along and across the motion at the nine points; then the fit of both together and of three tracks moved by 0.5 deg."""
import sys; ARG = sys.argv[3:]; from cloudfit import *; import re
from search import known as kn
TR = {o['no']: o for o in json.load(open(sys.argv[2]))}; SUP = json.load(open(D / 'supp.json')); G = {}
for f in sorted(A.glob.glob(str(D / 'gct/x/anc/*.psv'))): A.table(open(f, errors='replace').read(), '|', 'OrbitSift', G)
ORB = np.load(D / 'anchors_orb.npz')
def places(nm):
    v = sorted({(round(x[0], 5), x[1], x[2], x[3]) for (f, n), L in G.items() if n == nm for x in L})
    if v: t = np.array([x[0] for x in v]) + 69.2 / 86400; return np.c_[t, A.uv(np.array([x[1] for x in v]), np.array([x[2] for x in v])), np.array([A.site(a, x[3]) for a, x in zip(t, v)]), np.full(len(v), .3)], 'positions'
    k = np.flatnonzero(ORB['name'] == nm)
    if len(k): q = ORB['P'][k[0]]; return q[np.isfinite(q[:, 0])], 'orbit'
    return None, 'none'
def solve(R_, y0, tref):
    U = R_[:, 1:4]; E, N = basis(U); sc = np.r_[np.full(3, .1), np.full(3, 1e-5)]
    f = lambda z: (lambda d: np.r_[(d * E).sum(1), (d * N).sum(1)] * AS / np.r_[R_[:, 7], R_[:, 7]])(model(y0 + z * sc, tref, R_[:, 0], R_[:, 4:7], T, gm, G0, 4.) - U)
    r = least_squares(f, np.zeros(6), x_scale='jac', max_nfev=200); return y0 + r.x * sc, r
out = []
for a in ARG:
    nm, no = a.split('='); R_, how = places(nm); o = TR[no]; el = [x for x in SUP if x['name'] == nm]; d = dict(object=nm, signal=no, source=how)
    if R_ is None: d['note'] = 'no published positions; elements only'; print(d); out.append(d); continue
    cl = cloud.Cloud(no, n=300, span=5, track=o); F = Fit(cl); tref = float(R_[len(R_) // 2, 0]); best = None
    if el:
        e = el[0]
        for M in np.linspace(-np.pi, np.pi, 1441):
            y = elements_to_state(e['a'] * (1 - e['e']), e['e'], *np.radians([e['i'], e['node'], e['peri']]), M / (np.sqrt(K2) / e['a']**1.5))[0]; k = len(R_) // 2; w = y[:3] - R_[k, 4:7]; s = np.linalg.norm(w / np.linalg.norm(w) - R_[k, 1:4])
            if best is None or s < best[0]: best = (s, y)
        y, r = solve(R_, best[1], tref); t, O = F.t, F.O; m = model(y, tref, t, O, T, gm, G0, 4.); dd = (m - F.U) * AS; mo = np.gradient(F.U, axis=0); mo /= np.linalg.norm(mo, axis=1)[:, None]; cr = np.cross(F.U, mo); ra, de = np.degrees(np.arctan2(m[:, 1], m[:, 0])) % 360, np.degrees(np.arcsin(m[:, 2]))
        try: cv = np.linalg.inv(r.jac.T @ r.jac)
        except np.linalg.LinAlgError: cv = np.full((6, 6), np.nan)
        J = np.array([(model(y + np.eye(6)[j] * np.r_[np.full(3, .1), np.full(3, 1e-5)][j] * .01, tref, t[4:5], O[4:5], T, gm, G0, 4.)[0] - m[4]) / .01 * AS for j in range(6)]); er = float(np.sqrt(np.trace(J.T @ cv @ J)))
        d.update(n=len(R_), span_yr=round(float(np.ptp(R_[:, 0]) / 365.25), 2), rms_arcsec=round(float(np.sqrt((r.fun**2).mean()) * R_[0, 7]), 2), along=np.round((dd * mo).sum(1), 1).tolist(), across=np.round((dd * cr).sum(1), 1).tolist(), pred_error_arcsec=round(er, 2), mid=[round(float(np.ravel(ra)[4]), 5), round(float(np.ravel(de)[4]), 5)], rate_diff_arcsec_day=np.round(np.polyfit(t - t[4], np.c_[(dd * mo).sum(1), (dd * cr).sum(1)], 1)[0], 2).tolist(), r_au=round(float(np.linalg.norm(y[:3])), 1))
    PL = lambda q: (q.pop('best', None), q)[1]
    k = np.unique(np.round(np.linspace(0, len(R_) - 1, 8)).astype(int)); Q = R_[k].copy(); Q[:, 7] = 1. if how == 'positions' else 1.5
    d['joint'] = PL(F.run(Q, [np.median(cl.p, 0), cl.p[0], cl.p[1]])); d['moved'] = []
    for x in range(3):
        o2 = json.loads(json.dumps(o)); an = 2.1 * x + .7; o2['track']['dec'] = (np.array(o2['track']['dec']) + .5 * np.sin(an)).tolist(); o2['track']['ra'] = (np.array(o2['track']['ra']) + .5 * np.cos(an) / np.cos(np.radians(o2['track']['dec'][4]))).tolist()
        c2 = cloud.Cloud(no, n=300, span=5, track=o2); f2 = Fit(c2).run(Q, [np.median(c2.p, 0), c2.p[0], c2.p[1]]); d['moved'].append([f2['chi2'], f2['p']])
    print(json.dumps(d), flush=True); out.append(d)
json.dump(out, open(D / 'confirm.json', 'w'), indent=0)
