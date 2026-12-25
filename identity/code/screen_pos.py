"""Position screen of RULES.md: our place at the time of every published tracklet.  screen_pos.py ORBITS.json OUT.json COPIES LIST.npz...
S = 3 x long axis of the 1-sigma error. Kept: within 30" + 5 S, and motion (spans over 0.02 d) within 20% or 3"/h. Copies: the whole path moved by 0.2 to 3 deg.
Note: an orbit epoch must lie on the whole-day grid of core.py, as those of ours.py do; other epochs are moved in a straight line, which is not exact (see known/KNOWN-1.md)."""
import sys, json, numpy as np, core
from numba import njit, prange
T0, T1 = 2433300.5, 2462500.5; DAYS = np.arange(T0, T1 + 1, 2.)
def prep(o):
    """Geocentric unit vectors on the grid and S (deg). o has state, epoch, and p, F, o0, cov if known."""
    ob = core.earth(DAYS); X = np.array(o['state']); t0 = float(np.round(o['epoch'] - core.TG) + core.TG); X = np.r_[X[:3] + (t0 - o['epoch']) * X[3:], X[3:]]
    D = core.look(X, t0, DAYS, ob, core.P, core.MASS); g = np.linalg.norm(D, axis=1)[:, None]; U = D / g; S = np.zeros(len(DAYS))
    if 'cov' in o:
        p, F, o0, V = (np.array(o[k]) for k in ('p', 'F', 'o0', 'cov')); w, v = np.linalg.eigh(V / np.outer(np.sqrt(np.diag(V)), np.sqrt(np.diag(V)))); A = v * np.sqrt(np.maximum(w, 0)) * np.sqrt(np.diag(V))[:, None]; C = np.zeros((len(DAYS), 3, 3))
        for k in range(6):
            q = 2 * [None]
            for j, s in enumerate((.3, -.3)): d = core.look(core.tostate(p + s * A[:, k], F, o0), o['epoch'], DAYS, ob, core.P, core.MASS); q[j] = d / np.linalg.norm(d, axis=1)[:, None]
            e = (q[0] - q[1]) / .6; C += e[:, :, None] * e[:, None, :]
        S = 3 * np.degrees(np.sqrt(np.linalg.eigvalsh(C)[:, -1]))
    return X, t0, U, S
def moved(U, a, b): e = np.stack([-U[:, 1], U[:, 0], 0 * U[:, 0]], 1); e /= np.linalg.norm(e, axis=1)[:, None]; v = U + a * e + b * np.cross(U, e); return v / np.linalg.norm(v, axis=1)[:, None]
@njit(parallel=True, cache=True)
def near(k, f, V, U, lim, cap):
    """Tracklets within lim(day) of the path; at most cap per thread block."""
    n = len(k); B = 16; out = -np.ones((B, cap), np.int64); c = np.zeros(B, np.int64)
    for b in prange(B):
        for i in range(b * n // B, (b + 1) * n // B):
            j = k[i]; g = f[i]
            if j < 0: continue
            d = 0.
            for m in range(3): x = U[j, m] * (1 - g) + U[j + 1, m] * g - V[i, m]; d += x * x
            if d < lim[j] and c[b] < cap: out[b, c[b]] = i; c[b] += 1
    return out, c
def load(f):
    z = np.load(f); L = {k: z[k] for k in z.files}; j = L['jd'][L['s']]; x = (j - T0) / 2; L['k'] = np.where((x >= 0) & (x < len(DAYS) - 1), x, -1).astype(np.int32); L['f'] = (x - np.floor(x)).astype('f4'); L['V'] = core.unit(L['ra'][L['s']], L['dec'][L['s']]).astype('f4'); return L
def observer(jd, stn, sat):
    t = core.utc2tdb(jd); o = core.earth(t)
    if np.isfinite(sat).all(): return o + sat, True
    g = core.ground(jd, stn); return (o, False) if g is None else (g, True)
def exact(L, i, X, t0, S, a, b):
    s = slice(L['s'][i], L['s'][i] + L['n'][i]); jd = L['jd'][s]; stn = L['stn'][s][0].tobytes().decode('latin1'); o, known = observer(jd, stn, L['sat'][s]); t = core.utc2tdb(jd); D = core.look(X, t0, t, o, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]
    if a or b: D = moved(D, a, b)
    u = core.unit(L['ra'][s], L['dec'][s]); E = np.stack([-D[:, 1], D[:, 0], 0 * D[:, 0]], 1); E /= np.linalg.norm(E, axis=1)[:, None]; N = np.cross(D, E); x = np.stack([((u - D) * E).sum(1), ((u - D) * N).sum(1)], 1) * core.AS; m = x.mean(0); sep = float(np.hypot(*m)); span = float(jd[-1] - jd[0]) if len(jd) > 1 else 0.; dv = v = None
    if span > .02:
        h = (jd - jd.mean()) * 24; r = (h[:, None] * x).sum(0) / (h * h).sum(); y = np.stack([(D * E[0]).sum(1), (D * N[0]).sum(1)], 1) * core.AS; w = (h[:, None] * (y - y.mean(0))).sum(0) / (h * h).sum(); v = float(np.hypot(*w)); dv = float(np.hypot(*r))
    lim = 30 + 5 * S * 3600 + (0 if known else 120); ok = bool(sep <= lim and (dv is None or dv <= max(3, .2 * v)))
    return ok, dict(key=L['key'][s][0].tobytes().decode('latin1').strip() if 'names' not in L else str(L['names'][L['nid'][i]]), stn=stn, jd=round(float(jd.mean()), 5), date=str(np.datetime64('1970-01-01T00:00') + np.timedelta64(int((jd.mean() - 2440587.5) * 1440), 'm')), n=len(jd), span_h=round(span * 24, 2), sep=round(sep, 2), off=[round(float(q), 2) for q in m], S=round(float(S * 3600), 2), v=v and round(v, 2), dv=dv and round(dv, 2), mag=round(float(L['mag'][s][0]), 1), station_known=known)
def screen(L, pre, copies, rng):
    X, t0, U, S = pre; test = S < 1; near_ = []; kept = []; per = np.zeros(copies, int); cl = lambda lim: np.where(test[:-1] & test[1:], (2 * np.sin(np.radians(np.maximum(S[:-1], S[1:]) * 5 + lim) / 2))**2, -1.)
    c1 = 0
    out, c = near(L['k'], L['f'], L['V'], U, cl(.06), 200000); assert c.max() < 200000
    for i in out[out >= 0]:
        ok, r = exact(L, i, X, t0, max(S[L['k'][i]], S[L['k'][i] + 1]), 0, 0); r['motion'] = ok; (kept if ok else near_).append(r)
    for q in range(copies):
        r, h = np.radians(rng.uniform(.2, 3)), rng.uniform(0, 2 * np.pi); a, b = r * np.cos(h), r * np.sin(h); out, c = near(L['k'], L['f'], L['V'], moved(U, a, b), cl(.06), 200000)
        for i in out[out >= 0]: per[q] += exact(L, i, X, t0, max(S[L['k'][i]], S[L['k'][i] + 1]), a, b)[0]
    return kept, sorted(near_, key=lambda r: r['sep'])[:5], per
if __name__ == '__main__':
    O = json.load(open(sys.argv[1])); rng = np.random.default_rng(3); res = {}; PRE = {k: prep(o) for k, o in O.items()}
    for k, p in PRE.items(): res[k] = dict(S_arcsec={str(1949 + int((d - 2433282.5) / 365.25)): round(float(p[3][int((d - T0) / 2)] * 3600), 1) for d in range(2433400, 2461500, 3652)}, not_testable_days=int((p[3] >= 1).sum() * 2), lists={})
    for f in sys.argv[4:]:
        L = load(f); nm = f.split('/')[-1][:-4]; print('==', nm, len(L['s']), 'tracklets', flush=True)
        for k in O:
            kept, close, per = screen(L, PRE[k], int(sys.argv[3]), rng); res[k]['lists'][nm] = dict(kept=kept, close_but_other_motion=close, copies=len(per), kept_per_copy=float(per.mean()) if len(per) else None)
            print(k, 'kept', len(kept), '| per copy %.3f' % (per.mean() if len(per) else -1), '|', '; '.join(f"{r['key']} {r['date'][:10]} {r['stn']} n{r['n']} sep {r['sep']} dv {r['dv']}/{r['v']} S {r['S']}" for r in kept[:12]), flush=True)
    json.dump(res, open(sys.argv[2], 'w'), indent=0)
