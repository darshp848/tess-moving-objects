"""Can one orbit join a one-sector TESS track and a catalog object seen for only days or weeks in another year?

  python tools/k/shortarc.py KNOWN_DATADIR control|peaks|moved [zmin]

The forward check fails for short arcs: the catalog orbit is good near its observations and can be degrees wrong in the
TESS year. So take two places of the catalog object where it was observed (last day of observation and up to 10 days
before, from its catalog orbit), add five places of the TESS track, and fit one barycentric two-body orbit to all seven.
Candidates: MPCORB one-opposition objects with a > 5.5 au whose distance and place are roughly compatible.
"""
import gzip, json, sys, datetime as dt, time
import numpy as np
from scipy.optimize import least_squares
from desk import *
from kernels import K2, propagate, drift, elements_to_state
from jplephem.spk import SPK

SIG_TESS, SIG_CAT = 15., 2.          # arcsec
C_LIGHT = 173.144632674


class Cat:
    def __init__(s, D, K):
        B62 = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}; rows = []
        with gzip.open(f'{D}/mpc/MPCORB.DAT.gz', 'rt', encoding='latin1') as f:
            for l in f:
                if l.startswith('-----'): break
            for l in f:
                if len(l) < 202 or 'days' not in l[127:136]: continue
                try:
                    e, a = float(l[70:79]), float(l[92:103])
                    if not a > 5.5 or e >= 1: continue
                    p = l[20:25]; ep = dt.date({'I': 18, 'J': 19, 'K': 20}[p[0]] * 100 + int(p[1:3]), B62[p[3]], B62[p[4]]).toordinal() + 1721424.5
                    t = dt.datetime.strptime(l[194:202], '%Y%m%d').date().toordinal() + 1721425.0
                    rows.append((l[166:194].strip(), ep, t, float(l[26:35]), e, float(l[37:46]), float(l[48:57]), float(l[59:68]), a, int(l[127:131])))
                except (ValueError, KeyError): continue
        g = lambda k: np.array([r[k] for r in rows])
        a, e, ep, tl, arc = g(8), g(4), g(1), g(2), g(9); r = np.radians
        Y = elements_to_state(a * (1 - e), e, r(g(7)), r(g(6)), r(g(5)), ((r(g(3)) + np.pi) % (2 * np.pi) - np.pi) / (np.sqrt(K2) / a**1.5))
        S = SPK.open(f'{D}/jpl/de440s.bsp'); AU = 149597870.7
        lo, hi = int(min(ep.min(), tl.min()) - 60), int(max(ep.max(), tl.max()) + 60); grid0 = lo + .5; tt = grid0 + np.arange(2 * (hi - lo) + 1) * .5
        seg = lambda x, y: S[x, y].compute(tt).T / AU
        sun = seg(0, 10); emb = seg(0, 3); earth = emb + seg(3, 399)
        T = np.stack([seg(0, 1), seg(0, 2), earth, emb + seg(3, 301), *[seg(0, k) for k in (4, 5, 6, 7, 8)]], 1) - sun[:, None]
        gm = K2 / np.array([6023682.156, 408523.7187, 332946.0487, 27068703.2, 3098703.59, 1047.348625, 3497.9018, 22902.95, 19412.26])
        s.mu = K2 * (1 + float((gm / K2).sum()))
        t2 = tl - np.clip(arc - 1, 2, 10); ti = np.round(np.r_[tl, t2] - grid0).astype(int); days = np.unique(ti)
        off = np.round(ep - grid0) - (ep - grid0)
        for i in np.flatnonzero(np.abs(off) > 1e-9): drift(Y[i], off[i])
        O = propagate(Y, ep + off, grid0, .5, T, gm, days, np.full(len(Y), 4, np.int64))
        n = len(rows); k = np.searchsorted(days, ti); idx = np.r_[np.arange(n), np.arange(n)]; st = O[k, idx].astype(float)
        tobs = grid0 + days[k]; sb = np.array([S[0, 10].compute(t) / AU for t in grid0 + days]); ob = np.array([(S[0, 3].compute(t) + S[3, 399].compute(t)) / AU for t in grid0 + days])
        bary = st[:, :3] + sb[k]; d = bary - ob[k]; dist = np.linalg.norm(d, axis=1); d = bary - (st[:, 3:]) * (dist / C_LIGHT)[:, None] - ob[k]
        u = d / np.linalg.norm(d, axis=1)[:, None]
        s.name = [x[0] for x in rows]; s.arc = arc; s.t = np.c_[tobs[:n], tobs[n:]]; s.u = np.stack([u[:n], u[n:]], 1); s.o = np.stack([ob[k][:n], ob[k][n:]], 1)
        s.r = np.linalg.norm(st[:n, :3], axis=1); s.i = g(5); s.K = K; s.S = S; s.AU = AU
        # heliocentric direction and distance now, for the cut at the TESS date
        s.st0 = st[:n]; s.t0 = tobs[:n]


def near(c, tref, x_helio, r_est):
    """Objects whose catalog orbit puts them within 40 deg (as seen from the Sun) and 35% in distance of the track's point."""
    y = c.st0.copy()
    for i in range(len(y)): drift(y[i], tref - c.t0[i])
    r = np.linalg.norm(y[:, :3], axis=1); cos = (y[:, :3] @ x_helio) / r / np.linalg.norm(x_helio)
    return np.flatnonzero((cos > np.cos(np.radians(40))) & (np.abs(r / r_est - 1) < .35))


def fit(c, j, tess_t, tess_u, tess_o, y0, tref):
    sc = np.sqrt(c.mu / K2)
    t = np.r_[tess_t, c.t[j]]; U = np.r_[tess_u, c.u[j]]; Ob = np.r_[tess_o, c.o[j]]
    sig = np.radians(np.r_[np.full(len(tess_t), SIG_TESS), np.full(2, SIG_CAT)] / 3600)
    ra = np.arctan2(U[:, 1], U[:, 0]); dec = np.arcsin(U[:, 2])
    E = np.c_[-np.sin(ra), np.cos(ra), 0 * ra]; N = np.c_[-np.sin(dec) * np.cos(ra), -np.sin(dec) * np.sin(ra), np.cos(dec)]

    def res(p):
        out = np.empty((len(t), 2))
        for k in range(len(t)):
            tau = 0.; base = np.r_[p[:3], p[3:] / sc]
            for _ in range(2):
                y = base.copy(); drift(y, (t[k] - tref - tau) * sc); d = y[:3] - Ob[k]; tau = np.linalg.norm(d) / C_LIGHT
            d /= np.linalg.norm(d); out[k] = (d - U[k]) @ E[k], (d - U[k]) @ N[k]
        return (out / sig[:, None]).ravel()
    return least_squares(res, y0, method='lm', x_scale=[5, 5, 5, 1e-3, 1e-3, 1e-3], max_nfev=60)


def track_data(c, f, h):
    """TESS places, observer (barycentric) and a starting state from the peak."""
    p = track(f, h); t = np.array(p['btjd'])[::2] + 2457000.; U = vec(np.array(p['ra'])[::2], np.array(p['dec'])[::2])
    sun = lambda x: c.S[0, 10].compute(x) / c.AU
    O = np.array([np.array([np.interp(x, c.K.T[:, 0], c.K.T[:, k]) for k in (1, 2, 3)]) for x in t])
    tref = h['tref'] + 2457000.
    m = field_meta(f); w = load.get_wcs(m); tt = np.linspace(m['t0'], m['t1'], 9); obs = geom.observer(np.array([m['t0'], m['t1']]))
    cx, cy = (h['tx'] + 128, h['ty'] + 128) if 'tx' in h else [int(np.clip(h[k], 0, 2047)) // 256 * 256 + 128 for k in 'xy']
    T = geom.Tile(w, cx, cy, tt, obs, h['tref'])
    x = T.R0 + h['delta'] * T.n; v = h['va'] * T.e + h['vb'] * T.q
    sv = (sun(tref + .5) - sun(tref - .5))
    return t, U, O, x + sun(tref), v + sv, x, tref


def best(c, f, h, limit=None):
    t, U, O, xb, vb, xh, tref = track_data(c, f, h)
    cand = near(c, tref, xh, np.linalg.norm(xh))
    if limit is not None: cand = np.intersect1d(cand, limit)
    out = []
    nhat = (xb - O[2]) / np.linalg.norm(xb - O[2])
    for j in cand:
        sol = None
        for scale, vr in ((1., 0.), (1., .0012), (1., -.0012), (c.r[j] / np.linalg.norm(xh), 0.)):
            y0 = np.r_[O[2] + (xb - O[2]) * scale, vb * (1 if scale == 1 else scale**-.5) + vr * nhat]
            q = fit(c, j, t, U, O, y0, tref)
            chi = float(2 * q.cost)
            if sol is None or chi < sol[0]: sol = (chi, q.x)
            if chi < 30: break
        out.append((sol[0], c.name[j], int(c.arc[j]), sol[1]))
    out.sort(key=lambda v: v[0])
    return len(cand), out[:3]


def main(D, mode, zmin):
    K = Known(D); c = Cat(D, K); peaks, _ = collect()
    if mode == 'control':
        for f, m, x, y, truth in [('s0011_1_3', 'fast', 220.1, 582.0, '2025 MT437'), ('s0039_1_4', 'fast', 1292.0, 144.1, '2025 MT437'), ('s0033_1_3', 'fast', 746.0, 485.9, '2026 GW20')]:
            h = next((h for h in peaks.get((f, m), []) if np.hypot(h['x'] - x, h['y'] - y) < 4), None)
            if h is None: print(truth, 'peak not found'); continue
            n, out = best(c, f, h); print(f, truth, 'candidates', n, 'in list', truth in c.name, [(v[1], round(v[0], 1), v[2]) for v in out], flush=True)
        return
    shard, of = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 1)
    f_ = OUT / f'shortarc_{mode}.json'; done = json.loads(f_.read_text()) if f_.exists() else {}
    if of > 1:
        have = set(done); f_ = OUT / f'shortarc_{mode}_{shard}.json'; done = json.loads(f_.read_text()) if f_.exists() else {}
    C = json.loads((OUT / 'checks.json').read_text())
    todo = [(f, m, h) for (f, m), L in peaks.items() for h in L if h.get('good') and h['z'] >= zmin]
    todo.sort(key=lambda a: -a[2]['z']); t0 = time.time()
    for n_, (f, m, h) in enumerate(todo):
        k = key(f, m, h); ch = C.get(k)
        if n_ % of != shard or (of > 1 and k in have) or k in done or not ch or (ch['cands'] and ch['cands'][0]['sure'] == 'match'): continue
        g = h
        if mode == 'moved': g = dict(h, x=(h['x'] + 300) % 2048, y=(h['y'] + 200) % 2048); g.pop('tx', None); g.pop('ty', None)
        try: n, out = best(c, f, g)
        except Exception as e: print('ERR', k, repr(e), flush=True); continue
        done[k] = dict(z=h['z'], n=n, best=[dict(name=v[1], chi2=round(v[0], 1), arc_days=v[2]) for v in out])
        f_.write_text(json.dumps(done))
        if out and out[0][0] < 60: print('HIT', k, h['z'], [(v[1], round(v[0], 1), v[2]) for v in out[:2]], flush=True)
        if n_ % 10 == 0: print(f'{time.time()-t0:.0f}s {n_}/{len(todo)} cand {n}', flush=True)
    print('SHORTARC done', mode, len(done), now())


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 8.)    # [shard of]
