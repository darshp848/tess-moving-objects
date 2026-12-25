"""Orbit screen of RULES.md. screen_orb.py ORBITS.json OUT.json COPIES mpc|jpl|FILE.csv
Place of each listed object from its own orbit at its first, middle and last observing date, against ours. Kept: at each testable date within 0.2 deg + 5 S. Comets of the MPC file: at perihelion time (no dates in that file), or on 1 January 2020 if that lies outside 1950 to 2027."""
import sys, gzip, csv, json, datetime as dt, numpy as np, core
from numba import njit, prange
from screen_pos import prep, moved, T0, DAYS
EC = np.radians(23.4392911); Q = np.array([[1, 0, 0], [0, np.cos(EC), -np.sin(EC)], [0, np.sin(EC), np.cos(EC)]])
@njit(cache=True)
def kepler(q, e, dt_):
    """Position and speed in the orbit plane, dt_ days after perihelion; any e."""
    mu = 0.00029591220828411951
    if abs(e - 1) < 1e-9: e = 1 - 1e-9
    a = q / (1 - e)
    if e < 1:
        n = np.sqrt(mu / a**3); m = (n * dt_ + np.pi) % (2 * np.pi) - np.pi; E = m if e < .8 else np.pi * np.sign(m) * min(1., abs(m)**(1 / 3.))
        for _ in range(200):
            d = (E - e * np.sin(E) - m) / (1 - e * np.cos(E)); d = max(-1., min(1., d)); E -= d
            if abs(d) < 1e-13: break
        c, s = np.cos(E), np.sin(E); b = np.sqrt(1 - e * e); r = a * (1 - e * c); return a * (c - e), a * b * s, -np.sqrt(mu * a) / r * s, np.sqrt(mu * a) * b / r * c
    n = np.sqrt(mu / -a**3); m = n * dt_; E = np.arcsinh(m / e)
    for _ in range(200):
        d = (e * np.sinh(E) - E - m) / (e * np.cosh(E) - 1); d = max(-1., min(1., d)); E -= d
        if abs(d) < 1e-13: break
    c, s = np.cosh(E), np.sinh(E); b = np.sqrt(e * e - 1); r = a * (1 - e * c); return a * (c - e), -a * b * s, -np.sqrt(-mu * a) / r * s, np.sqrt(-mu * a) * b / r * c
@njit(parallel=True, cache=True)
def places(q, e, i, om, w, tp, ep, T, OB, R, P, M, TG):
    n = len(q); U = np.full((n, 3, 3), np.nan); ST = np.full((n, 6), np.nan)
    for k in prange(n):
        t0 = np.round(ep[k] - TG) + TG
        if not (q[k] > 0) or t0 < TG + 60 or t0 > TG + len(P) - 60: continue
        x, y, vx, vy = kepler(q[k], e[k], t0 - tp[k]); co, so, cw, sw, ci, si = np.cos(om[k]), np.sin(om[k]), np.cos(w[k]), np.sin(w[k]), np.cos(i[k]), np.sin(i[k])
        A = np.array([[co * cw - so * sw * ci, -co * sw - so * cw * ci], [so * cw + co * sw * ci, -so * sw + co * cw * ci], [sw * si, cw * si]]); B = R @ A; j = int(t0 - TG); X = np.empty(6)
        for m in range(3): X[m] = B[m, 0] * x + B[m, 1] * y + P[j, 0, m]; X[3 + m] = B[m, 0] * vx + B[m, 1] * vy + (P[j + 1, 0, m] - P[j - 1, 0, m]) / 2
        ST[k] = X; g = np.isfinite(T[k]) & (T[k] > TG + 300) & (T[k] < TG + len(P) - 60)
        if not g.any(): continue
        D = core.look(X, t0, T[k][g], OB[k][g], P, M); u = 0
        for m in range(3):
            if g[m]: U[k, m] = D[u] / np.sqrt((D[u]**2).sum()); u += 1
    return U, ST
B62 = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}
J = lambda y, m, d: dt.date(int(y), int(m), 1).toordinal() + 1721423.5 + float(d)
def ej(s): return J({'I': 18, 'J': 19, 'K': 20}[s[0]] * 100 + int(s[1:3]), B62[s[3]], B62[s[4]])
def mpc():
    L = []; seen = 0; cl = [0, 0]
    for f in ('MPCORB.DAT.gz', 'DAILY.DAT'):
        for l in (gzip.open(core.DL / 'mpc' / f, 'rt', encoding='latin1') if f.endswith('gz') else open(core.DL / 'mpc' / f, encoding='latin1')):
            if len(l) < 202 or l[0] == '-': continue
            try: e, a, n = float(l[70:79]), float(l[92:103]), float(l[80:91]); ep = ej(l[20:25])
            except (ValueError, KeyError): continue
            seen += 1; short = 'days' in l[127:136]; far = a > 5.5 or a * (1 - e) > 4.5 or e >= 1
            if not (far or short or l[105] in '6789'): continue
            cl[not far] += 1; m = (float(l[26:35]) + 180) % 360 - 180; last = J(l[194:198], l[198:200], float(l[200:202]) + .5) if l[194:202].isdigit() and '00' < l[198:200] < '13' else np.nan; first = last - float(l[127:131]) if short else np.nan
            L.append((l[166:194].strip() or l[:7], a * (1 - e), e, float(l[59:68]), float(l[48:57]), float(l[37:46]), ep - m / n, ep, first, last, l[105], 'far' if far else 'other', l[117:136].strip()))
    print('orbits read', seen, '| distant', cl[0], '| others with an arc in days or U 6 to 9', cl[1])
    c0 = len(L)
    for f in ('CometEls.txt', 'AllCometEls.txt'):
        for l in open(core.DL / 'mpc' / f, encoding='latin1'):
            try: tp = J(l[14:18], l[19:21], l[22:29]); at = tp if T0 < tp < DAYS[-1] else 2458849.5; L.append((l[102:158].strip() + (' (old)' if f[0] == 'A' else ''), float(l[30:39]), float(l[41:49]), float(l[71:79]), float(l[61:69]), float(l[51:59]), tp, J(l[81:85], l[85:87], l[87:89]) if l[81:89].strip() else tp, np.nan, at, 'C', 'comet', 'perihelion time' if at == tp else 'place of 1 January 2020'))
            except ValueError: pass
    print('comet orbits', len(L) - c0); return L
def table(f):
    L = []; fl = lambda r, *k: next((float(r[x]) for x in k if r.get(x) not in (None, '', 'None')), np.nan)
    def day(s):
        if not s or s == 'None': return np.nan
        try: return J(s[:4], s[5:7].replace('??', '07'), float(s[8:10].replace('??', '15') or 15) + .5)
        except ValueError: return np.nan
    for r in csv.DictReader(open(f, encoding='utf8')):
        q, e, tp, a = fl(r, 'q'), fl(r, 'e'), fl(r, 'tp'), fl(r, 'a'); ep = fl(r, 'epoch', 'epoch_mjd_tdb'); ep += 2400000.5 if ep < 1e5 else 0; q = a * (1 - e) if not np.isfinite(q) else q; m = fl(r, 'ma', 'mean_anomaly_deg')
        if not np.isfinite(tp): tp = ep - np.radians((m + 180) % 360 - 180) / np.sqrt(core.GM / a**3)
        L.append(((r.get('full_name') or r.get('catalogue_name') or r.get('name')).strip(), q, e, fl(r, 'i', 'i_deg'), fl(r, 'om', 'node', 'node_deg'), fl(r, 'w', 'peri', 'argp_deg'), tp, ep, day(r.get('first_obs') or r.get('first_date_utc')), day(r.get('last_obs') or r.get('last_date_utc')), r.get('condition_code', ''), r.get('kind', ''), r.get('data_arc', '')))
    return L
def run(O, L, copies, rng):
    N = [l[0] for l in L]; V = np.array([l[1:10] for l in L], float); q, e, i, om, w, tp, ep, a, b = V.T; T = np.stack([a, (a + b) / 2, b], 1); T[(T < T0) | (T > DAYS[-1])] = np.nan; ok = np.isfinite(T); OB = np.full((len(L), 3, 3), np.nan); OB[ok] = core.earth(T[ok]); U, ST = places(q, e, *map(np.radians, (i, om, w)), tp, ep, T, OB, Q, core.P, core.MASS, core.TG); bad = ~np.isfinite(U[:, 2, 0]); print('objects', len(L), 'without a place at the last date', bad.sum(), [N[k] for k in np.flatnonzero(bad)[:5]]); out = {}
    g = np.isfinite(U[:, :, 0]); y = np.where(g, (T - T0) / 2, 0); y = np.where(g & (y >= 0) & (y < len(DAYS) - 1), y, 0); g &= y > 0; k = y.astype(int); f = (y - k)[..., None]
    for o, x in O.items():
        X, t0, W, S = prep(x); s = np.maximum(S[k], S[k + 1]); test = g & (s < 1); lim = .2 + 5 * s; lat = np.arcsin(np.clip(W[:, 2], -1, 1))
        def sep(W): v = W[k] * (1 - f) + W[k + 1] * f; return 2 * np.degrees(np.arcsin(np.minimum(np.linalg.norm(v - U, axis=2) / 2, 1)))
        d = sep(W); keep = np.where(test, d <= lim, True).all(1) & test.any(1); z = np.where(test, d, 0).max(1); z[~test.any(1)] = 999; near = np.argsort(z)[:6]; per = []
        for _ in range(copies): r, h = np.radians(rng.uniform(.2, 3)), rng.uniform(0, 2 * np.pi); c = sep(moved(W, r * np.cos(h), r * np.sin(h))); per.append(int((np.where(test, c <= lim, True).all(1) & test.any(1)).sum()))
        rec = lambda j: dict(name=N[j], sep_deg=[None if not test[j, m] else round(float(d[j, m]), 3) for m in range(3)], S_deg=round(float(s[j].max()), 4), last=float(T[j, 2]), arc=L[j][12], U=L[j][10], cls=L[j][11], el=[round(float(v), 3) for v in (q[j] / (1 - e[j]) if abs(e[j] - 1) > 1e-6 else np.inf, e[j], i[j], om[j])])
        out[o] = dict(kept=[rec(j) for j in np.flatnonzero(keep)], nearest=[rec(j) for j in near], not_testable=int((~test.any(1)).sum()), kept_per_copy=float(np.mean(per)) if per else None, copies=copies); r = out[o]
        print(o, 'kept', len(r['kept']), '| per copy', r['kept_per_copy'], '| nowhere testable', r['not_testable'], '|', '; '.join(f"{x['name']} {x['sep_deg']} arc {x['arc']} a,e,i,node {x['el']}" for x in (r['kept'] or r['nearest'])[:4]), flush=True)
    return out
if __name__ == '__main__':
    L = mpc() if sys.argv[4] == 'mpc' else table(sys.argv[4]); json.dump(dict(objects=len(L), res=run(json.load(open(sys.argv[1])), L, int(sys.argv[3]), np.random.default_rng(5))), open(sys.argv[2], 'w'), indent=0)
