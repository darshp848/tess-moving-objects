"""Comets and other listed orbits with a similar orbit (three/RULES.md, job 1, "A34, comets"). comets.py ORBITS.json POSITIONS.json OUT.json JPL.csv TABLE.csv...
Listed: orbit planes within 5 deg and q within 0.5 au, for the orbit as listed or carried to January 2021. For each: angle between the directions of perihelion, its place at our middle image against ours,
its place against ours at its own perihelion time nearest to 2020 (miss under 1 deg = not decided), and the nearest it can come to our place at our middle image if its time of perihelion is free.
Comets marked lost or last seen before 1965: listed by the Tisserand value for Jupiter too (within 0.1), whatever their plane, in case a pass near Jupiter has changed one of the two orbits. The nearest approach of ours to Jupiter since 1949 is computed."""
import sys, csv, json, numpy as np, core, screen_orb as so, wide
from mine import data
O = json.load(open(sys.argv[1])); PJ = json.load(open(sys.argv[2])); out = {}; r = np.radians; CY = lambda e: e is not None
T = so.table(sys.argv[4]); N = [(x[0], 'comet' if x[11].startswith('c') else 'other', 'JPL', x) for x in T]
N += [(x[0], 'comet', 'MPC', (*x[:8], np.nan, np.nan, '', '', '')) for x in so.mpc() if x[11] == 'comet']
for f in sys.argv[5:]: N += [(x[0], 'other', f.split('/')[-1][:-4], x) for x in so.table(f)]
V = np.array([x[3][1:10] for x in N], float); q, e, i, om, w, tp, ep, fo, lo = V.T; ok = np.isfinite(V[:, :6]).all(1); pole = lambda i, o: np.stack([np.sin(i) * np.sin(o), -np.sin(i) * np.cos(o), np.cos(i)], -1); peri = lambda i, o, w: np.stack([np.cos(o) * np.cos(w) - np.sin(o) * np.sin(w) * np.cos(i), np.sin(o) * np.cos(w) + np.cos(o) * np.sin(w) * np.cos(i), np.sin(w) * np.sin(i)], -1)
ang = lambda a, b: np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1))); nan3 = np.full((len(V), 3), np.nan)
_, ST = so.places(q, e, r(i), r(om), r(w), tp, ep, nan3, np.zeros((len(V), 3, 3)), so.Q, core.P, core.MASS, core.TG); t0 = np.round(ep - core.TG) + core.TG; J21 = 2459245.5; good = np.isfinite(ST).all(1)
aJ = 5.2026; tj = lambda a, e, i: aJ / a + 2 * np.cos(i) * np.sqrt(np.maximum(a / aJ * (1 - e**2), 0))
def oscul(X, t):
    el = core.elements(X, t); R = np.array([[1, 0, 0], [0, np.cos(so.EC), np.sin(so.EC)], [0, -np.sin(so.EC), np.cos(so.EC)]]); k = int(round(t - core.TG)); x = R @ (X[:3] - core.P[k, 0]); v = R @ (X[3:] - (core.P[k + 1, 0] - core.P[k - 1, 0]) / 2); h = np.cross(x, v); ev = np.cross(v, h) / core.GM - x / np.linalg.norm(x); a = el['a']; el['pd'] = ev / np.linalg.norm(ev); el['h'] = h / np.linalg.norm(h)
    if el['e'] < 1: E = np.arctan2((x @ v) / np.sqrt(core.GM * a), 1 - np.linalg.norm(x) / a); M = E - el['e'] * np.sin(E); el['P'] = 2 * np.pi / np.sqrt(core.GM / a**3); el['T'] = t - M / (2 * np.pi) * el['P']
    return el
for k, o in O.items():
    X = np.array(o['state']); Y = core.prop(X[:3], X[3:], o['epoch'], np.array([J21]), core.P, core.MASS)[0]; el = oscul(Y, J21); C = wide.curves(o, data(k, PJ)[0]); jd = []
    for z in C[0][::12]: s = core.tostate(z, C[1], C[2]); t = np.arange(2433400.5, 2461400.5, 4.); p = core.prop(s[:3], s[3:], C[3], t, core.P, core.MASS); d = np.linalg.norm(p[:, :3] - core.P[(t - core.TG).astype(int), 1], axis=1); m = d.argmin(); jd.append((round(float(d[m]), 3), round(2000 + (t[m] - 2451545) / 365.25, 2)))
    me = dict(a=el['a'], e=el['e'], i=el['i'], node=el['node'], q=el['q'], perihelion=round(2000 + (el['T'] - 2451545) / 365.25, 2), period_yr=el['P'] / 365.25, tisserand=float(tj(el['a'], el['e'], r(el['i']))), nearest_to_jupiter_au_and_year_at_minus3_to_3_sigma=jd); print(k, me)
    d1 = ang(pole(r(i), r(om)), el['h']); near = ok & (d1 < 5) & (abs(q - el['q']) < .5); cand = good & ~near & (d1 < 25) & (abs(q - el['q']) < 3); g2 = []          # orbits that changed since their epoch
    for j in np.flatnonzero(cand | near & good):
        Z = core.prop(ST[j, :3].copy(), ST[j, 3:].copy(), t0[j], np.array([J21]), core.P, core.MASS)[0]; x = oscul(Z, J21)
        if near[j] or ang(x['h'], el['h']) < 5 and abs(x['q'] - el['q']) < .5: g2.append((j, x))
    done = {j: x for j, x in g2}; L = []; t = data(k, PJ)[0].t; tm = float(np.sort(t[:data(k, PJ)[1]])[data(k, PJ)[1] // 2]); ob = core.earth(np.array([tm])); D0 = core.look(X, o['epoch'], np.array([tm]), ob, core.P, core.MASS)[0]; u0 = D0 / np.linalg.norm(D0)
    for j in sorted(set(np.flatnonzero(near)) | set(done)):
        x = done.get(j); rec = dict(name=N[j][0], kind=N[j][1], list=N[j][2], q=round(float(q[j]), 3), e=round(float(e[j]), 3), i=round(float(i[j]), 2), node=round(float(om[j]), 2), arc=N[j][3][12], seen=[None if not np.isfinite(v) else round(2000 + (v - 2451545) / 365.25, 1) for v in (fo[j], lo[j])], planes_deg=round(float(d1[j]), 2), perihelion_directions_deg=round(float(ang(peri(r(i[j]), r(om[j]), r(w[j])), el['pd'])), 1))
        if x is not None:
            A = core.look(ST[j], t0[j], np.array([tm]), ob, core.P, core.MASS)[0]; rec['miss_at_our_image_deg'] = round(float(ang(A / np.linalg.norm(A), u0)), 2); rec['distance_au'] = [round(float(np.linalg.norm(A)), 2), round(float(np.linalg.norm(D0)), 2)]; rec.update(planes_2021_deg=round(float(ang(x['h'], el['h'])), 2), q_2021=round(float(x['q']), 3), perihelion_directions_2021_deg=round(float(ang(x['pd'], el['pd'])), 1))
            tq = x['T'] + (round((2458849.5 - x['T']) / x['P']) * x['P'] if x['P'] < 40000 else 0) if 'T' in x else tp[j]
            if core.TG + 400 < tq < core.TG + len(core.P) - 400: oq = core.earth(np.array([tq])); a1 = core.look(ST[j], t0[j], np.array([tq]), oq, core.P, core.MASS)[0]; a2 = core.look(X, o['epoch'], np.array([tq]), oq, core.P, core.MASS)[0]; rec['its_perihelion'] = round(2000 + (tq - 2451545) / 365.25, 2); rec['miss_then_deg'] = round(float(ang(a1 / np.linalg.norm(a1), a2 / np.linalg.norm(a2))), 2)
        # free timing: the orbit as listed, any place on it
        ee = min(e[j], .9999); nu = r(np.arange(-150, 150, .1)); rr = q[j] * (1 + ee) / (1 + ee * np.cos(nu)); pd, nh = peri(r(i[j]), r(om[j]), r(w[j])), pole(r(i[j]), r(om[j])); H = (np.cos(nu)[:, None] * pd + np.sin(nu)[:, None] * np.cross(nh, pd)) * rr[:, None]; H = H @ so.Q.T + core.P[int(tm - core.TG), 0] - ob[0]; dd = np.linalg.norm(H, axis=1); s = ang(H / dd[:, None], u0); y = s.argmin(); rec['free_timing'] = dict(miss_deg=round(float(s[y]), 2), distance_au=round(float(dd[y]), 2)); L.append(rec)
    L.sort(key=lambda x: (x['kind'] != 'comet', x.get('miss_at_our_image_deg', 999))); c = [x for x in L if x['kind'] == 'comet']; print(k, 'comets listed', len(c), 'others', len(L) - len(c)); [print('  ', json.dumps(x)) for x in c]; [print('   other', x['name'], x['q'], x['e'], x['planes_deg'], x.get('miss_at_our_image_deg'), x['arc']) for x in [y for y in L if y['kind'] != 'comet'][:4]]
    old = []
    if k == 'A34':
        for j in np.flatnonzero(ok & np.array([x[1] == 'comet' and x[2] == 'JPL' for x in N]) & (e < 1)):
            nm = N[j][0].strip(); lost = nm[:2] in ('D/', 'X/'); a = q[j] / (1 - e[j])
            if (lost or lo[j] < 2438761.5) and abs(tj(a, e[j], r(i[j])) - me['tisserand']) < .1 and a < 40: old.append(dict(name=nm, q=round(float(q[j]), 2), e=round(float(e[j]), 3), i=round(float(i[j]), 1), node=round(float(om[j]), 1), last_seen=round(2000 + (lo[j] - 2451545) / 365.25, 1), tisserand=round(float(tj(a, e[j], r(i[j]))), 2)))
        print('lost or not seen since 1965, Tisserand within 0.1:', old)
    allc = np.array([x[1] == 'comet' and x[2] == 'JPL' for x in N]); out[k] = dict(ours=me, comets_in_list=int(allc.sum()), lost_marked=int(sum(x[0].strip()[:2] in ('D/', 'X/') and x[2] == 'JPL' for x in N)), comets=c, others=len(L) - len(c), others_nearest=[x for x in L if x['kind'] != 'comet'][:5], others_e_over_015=[x for x in L if x['kind'] != 'comet' and x['e'] > .15], old_similar_tisserand=old)
json.dump(out, open(sys.argv[3], 'w'), indent=0, default=float)
