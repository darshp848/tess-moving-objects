"""The wide screen for an object with a loose orbit (three/RULES.md, job 1, "A34, wide screen").  wide.py ORBITS.json KEY POSITIONS.json OUT.json COPIES LIST.npz...
The one loose direction of the orbit is walked from -3 to +3 sigma in 49 steps; at each step the five other numbers are fitted again to our places (and the TESS track for A34). That gives a curve on the sky for every day,
bent where the true region is bent. Kept: a tracklet within 3 sigma (of the five other directions) + 60 arcsec of the curve, and, if it spans over 0.02 day, a motion within 20 percent or 3 arcsec an hour of that of the nearest orbit.
No limit on S. Copies: all curves moved together by 0.2 to 3 deg (seen from the middle orbit)."""
import sys, os, json, numpy as np, core, screen_pos as sp
from numba import njit, prange
from mine import data
DAYS = sp.DAYS; NS = 49; SG = np.linspace(-3, 3, NS)
def path(p, F, o0, ep, ob): D = core.look(core.tostate(p, F, o0), ep, DAYS, ob, core.P, core.MASS); return D / np.linalg.norm(D, axis=1)[:, None]
def curves(o, S):
    """Orbits along the loose direction, their paths (NS, days, 3), the error across (arcsec) and along (1 sigma) per day."""
    p, F, o0, V = (np.array(o[k]) for k in ('p', 'F', 'o0', 'cov')); ep = o['epoch']; ob = core.earth(DAYS); d = np.sqrt(np.diag(V)); w, v = np.linalg.eigh(V / np.outer(d, d)); A = v * np.sqrt(np.maximum(w, 0)) * d[:, None]
    def jac(p, h=.2): return np.stack([(path(p + h * A[:, k], F, o0, ep, ob) - path(p - h * A[:, k], F, o0, ep, ob)) / 2 / h for k in range(6)], 2) * core.AS      # day, xyz, 6
    M = jac(p); y = abs(DAYS - o['epoch']) < 366 * 8; Q = M[y].reshape(-1, 6); _, s, vt = np.linalg.svd(Q, full_matrices=False); B = A @ vt.T; B1, B5 = B[:, 0], B[:, 1:]
    O = []; C2 = []
    for x in SG:
        q = p + x * B1; c = np.zeros(5)
        for it in range(6):
            z = q + B5 @ c; r = core.resid(z, F, o0, ep, *S.args()); J = np.stack([(core.resid(z + .2 * B5[:, k], F, o0, ep, *S.args()) - core.resid(z - .2 * B5[:, k], F, o0, ep, *S.args())) / .4 for k in range(5)], 1); c = c - np.linalg.lstsq(J, r, rcond=None)[0]
        z = q + B5 @ c; r = core.resid(z, F, o0, ep, *S.args()); O.append(z); C2.append(float(r @ r))
    U = np.stack([path(z, F, o0, ep, ob) for z in O]); N = M @ vt.T; ac = np.sqrt((N[:, :, 1:]**2).sum((1, 2))); al = np.sqrt((N[:, :, 0]**2).sum(1)); return np.array(O), F, o0, ep, U, ac, al, np.array(C2), s
@njit(parallel=True, cache=True)
def near(k, f, V, U, lim, cap):
    """Tracklets within lim(day) (radians) of the curve of their day: list of index and nearest place on the curve."""
    n = len(k); B = 16; ns = U.shape[0]; out = -np.ones((B, cap), np.int64); at = np.zeros((B, cap)); ds = np.zeros((B, cap)); c = np.zeros(B, np.int64)
    for b in prange(B):
        a = np.empty((ns, 3))
        for i in range(b * n // B, (b + 1) * n // B):
            j = k[i]; g = f[i]
            if j < 0: continue
            m = (ns - 1) // 2; far = 0.
            for x in range(3): u = U[m, j, x] * (1 - g) + U[m, j + 1, x] * g - V[i, x]; far += u * u
            hl = 0.
            for e in (0, ns - 1):
                h = 0.
                for x in range(3): u = U[e, j, x] - U[m, j, x]; h += u * u
                hl = max(hl, h)
            if np.sqrt(far) > 1.6 * np.sqrt(hl) + lim[j] + .02: continue
            for q in range(ns):
                for x in range(3): a[q, x] = U[q, j, x] * (1 - g) + U[q, j + 1, x] * g - V[i, x]
            best = 9e9; bt = 0.
            for q in range(ns - 1):
                l = 0.; t = 0.
                for x in range(3): e = a[q + 1, x] - a[q, x]; l += e * e; t -= a[q, x] * e
                t = min(1., max(0., t / l)) if l > 0 else 0.; d = 0.
                for x in range(3): e = a[q, x] + t * (a[q + 1, x] - a[q, x]); d += e * e
                if d < best: best = d; bt = q + t
            if best < lim[j]**2 and c[b] < cap: out[b, c[b]] = i; at[b, c[b]] = bt; ds[b, c[b]] = np.sqrt(best); c[b] += 1
    return out, at, ds, c
def orbit_at(O, x): j = min(int(x), NS - 2); return O[j] + (x - j) * (O[j + 1] - O[j])
def check(L, i, x, C, a, b):
    """Exact test at the place x on the curve: true observer, light time, motion."""
    O, F, o0, ep, U, ac = C[:6]; X = core.tostate(orbit_at(O, x), F, o0); k = L['k'][i]; s = max(ac[k], ac[k + 1]) / 3600; ok, r = sp.exact(L, i, X, ep, 0., a, b); r['sigma_along'] = round(float(SG[0] + x * (SG[1] - SG[0])), 2); lim = 60 + 3 * s * 3600 + (0 if r['station_known'] else 120); r['limit'] = round(lim, 1); ok = r['sep'] <= lim and (r['dv'] is None or r['dv'] <= max(3, .2 * r['v'])); r['inside'] = bool(r['sep'] <= lim); return ok, r
if __name__ == '__main__':
    key = sys.argv[2]; o = json.load(open(sys.argv[1]))[key]; C = curves(o, data(key, json.load(open(sys.argv[3])))[0]); O, F, o0, ep, U, ac, al, c2, s = C; n = int(sys.argv[5]); rng = np.random.default_rng(7); yr = 2000 + (DAYS - 2451545) / 365.25
    ln = 2 * np.degrees(np.arcsin(np.clip(np.linalg.norm(np.diff(U, axis=0), axis=2) / 2, 0, 1))).sum(0); reg = {}
    for y in (1950, 1960, 1970, 1980, 1990, 2000, 2005, 2010, 2014, 2017, 2020, 2021.1, 2023, 2025, 2026.9): j = np.argmin(abs(yr - y)); reg[str(y)] = dict(length_deg=round(float(ln[j]), 3), across_1sigma_arcsec=round(float(ac[j]), 1), along_1sigma_arcsec=round(float(al[j]), 0), area_sq_deg=round(float(ln[j] * 2 * (60 + 3 * ac[j]) / 3600), 4))
    el = [core.elements(core.tostate(z, F, o0), ep) for z in O[::12]]; print(key, 'chi2 along the curve', [round(x, 1) for x in c2[::8]], 'elements at -3, -1.5, 0, 1.5, 3 sigma', [{a: round(float(b), 3) for a, b in e.items()} for e in el], '\n', json.dumps(reg), flush=True); res = dict(region=reg, chi2=c2.tolist(), elements=[{a: float(b) for a, b in e.items()} for e in el], lists={}); lim = np.radians((60 + 3 * np.maximum(ac[:-1], ac[1:]) + 30) / 3600)
    for f in sys.argv[6:]:
        L = sp.load(f); nm = f.split('/')[-1][:-4]; kept = []; inside = []
        l2 = lim; far = np.isfinite(L['sat'][L['s']]).all(1) & (np.linalg.norm(np.nan_to_num(L['sat'][L['s']]), axis=1) > 1e-4); print('==', nm, len(L['s']), 'tracklets, of far spacecraft', int(far.sum()), flush=True); per = []; pin = []
        out, at, ds, c = near(L['k'], L['f'], L['V'], U, l2, 100000); assert c.max() < 100000; m = out >= 0
        for i, x in zip(out[m], at[m]): ok, r = check(L, i, x, C, 0, 0); (kept if ok else inside).append(r) if r['inside'] else None
        for i in np.flatnonzero(far):                                     # their place differs from the geocentric one by more than the margin
            k = L['k'][i]
            if k < 0: continue
            s_ = slice(L['s'][i], L['s'][i] + 1); t = core.utc2tdb(L['jd'][s_]); ob = core.earth(t) + L['sat'][s_]; u = core.unit(L['ra'][s_], L['dec'][s_])[0]
            if np.linalg.norm(U[NS // 2, k] - u) > np.radians(12): continue
            W = np.array([(lambda D: D / np.linalg.norm(D))(core.look(core.tostate(z, F, o0), ep, t, ob, core.P, core.MASS)[0]) for z in O[::4]]); d = np.linalg.norm(W - u, axis=1); j = int(d.argmin()); lo, hi = max(0, j - 1), min(len(W) - 1, j + 1); e = W[hi] - W[lo]; x = 4 * (lo + (hi - lo) * float(np.clip((u - W[lo]) @ e / (e @ e), 0, 1)))
            if np.degrees(d.min()) < 1: ok, r = check(L, i, min(x, NS - 1.), C, 0, 0); (kept if ok else inside).append(r) if r['inside'] else None
        kept = list({(r['key'], r['jd'], r['stn']): r for r in kept}.values())
        for q in range(n):
            r_, h = np.radians(rng.uniform(.2, 3)), rng.uniform(0, 2 * np.pi); a, b = r_ * np.cos(h), r_ * np.sin(h); c0 = U[NS // 2]; e = np.stack([-c0[:, 1], c0[:, 0], 0 * c0[:, 0]], 1); e /= np.linalg.norm(e, axis=1)[:, None]; sh = sp.moved(c0, a, b) - c0; W = U + sh; W /= np.linalg.norm(W, axis=2)[:, :, None]; out, at, ds, c = near(L['k'], L['f'], L['V'], W, l2, 100000); m = out >= 0; k1 = k2 = 0
            for i, x in zip(out[m], at[m]): ok, r = check(L, i, x, C, a, b); k1 += ok; k2 += r['inside']
            per.append(k1); pin.append(k2)
        res['lists'][nm] = dict(tracklets=len(L['s']), kept=kept, inside_other_motion=len(inside), copies=n, kept_per_copy=float(np.mean(per)) if n else None, kept_per_copy_range=[int(min(per)), int(max(per))] if n else None, inside_per_copy=float(np.mean(pin)) if n else None); print(key, 'inside', len(inside) + len(kept), '(per copy %.1f)' % (np.mean(pin) if n else -1), 'kept', len(kept), 'per copy %.2f' % (np.mean(per) if n else -1), 'names', len({r['key'] for r in kept}), '|', '; '.join(f"{r['key']} {r['date'][:10]} {r['stn']} n{r['n']} sep {r['sep']}/{r['limit']} s {r['sigma_along']} dv {r['dv']}/{r['v']}" for r in kept[:8]), flush=True)
    json.dump({key: res}, open(sys.argv[4], 'w'), indent=0)
