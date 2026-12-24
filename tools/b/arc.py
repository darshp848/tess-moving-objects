#!/usr/bin/env python3
"""Extend one ZTF detection into a longer arc.   arc.py START.json OUTDIR [windows in days, e.g. 13 25 45 75]
START.json: {"mjd", "ra", "dec" (ICRS, from Earth's centre, at mjd), "mura", "mudec" (arcsec/day, astrometric, from Earth's centre), "dist", "epos", "evel", "smin", "smax"}
Orbit = place, rate, ln(distance), radial speed/distance at mjd; two-body. log L = z^2/2, z = S/N of the ZTF difference images summed along
the path (each image matched-filtered with its own PSF), plus Gaussian errors epos, evel on the starting place and rate.
Before a wider window is used, the NEW images alone are summed at the places predicted by the OLD orbits, and the same is done at
300 places shifted by 15 to 60 arcsec: that is the test. Then the orbit is fitted to all images."""
import json, math, os, pickle, sys, time, numpy as np, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import archives as A, ztf_stack as Z
from numba import njit
GM, C = A.GM, A.C; AS = math.pi / 648000


def kepler(X, V, dt):
    """Two-body positions. X, V (n, 3), dt (n, T) -> (n, T, 3)."""
    r = np.linalg.norm(X, axis=1); a = 1 / (2 / r - (V * V).sum(1) / GM); n = np.sqrt(GM / a ** 3); ec = 1 - r / a; es = (X * V).sum(1) / np.sqrt(GM * a); M = n[:, None] * dt; E = M.copy()
    for _ in range(12):
        f = E - ec[:, None] * np.sin(E) + es[:, None] * (1 - np.cos(E)) - M; E -= f / (1 - ec[:, None] * np.cos(E) + es[:, None] * np.sin(E))
    F = 1 - (a / r)[:, None] * (1 - np.cos(E)); G = dt - (E - np.sin(E)) / n[:, None]; return F[..., None] * X[:, None] + G[..., None] * V[:, None]


class Path:
    def __init__(s, o):
        s.o = o; s.t0 = o['mjd']; a, d = math.radians(o['ra']), math.radians(o['dec']); s.u = np.array([math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d)]); s.e = np.array([-math.sin(a), math.cos(a), 0]); s.q = np.cross(s.u, s.e); X, V = A.earth(s.t0); s.X0, s.V0 = X.reshape(3), V.reshape(3)
    def state(s, p):
        """p (n, 6): place (arcsec E, N), rate (arcsec/day E, N), ln distance, radial speed/distance (1/day). Heliocentric state at emission."""
        D = np.exp(p[:, 4:5]); u = s.u + (p[:, 0:1] * s.e + p[:, 1:2] * s.q) * AS; u /= np.linalg.norm(u, axis=1)[:, None]; w = (p[:, 2:3] * s.e + p[:, 3:4] * s.q) * AS; w -= (w * u).sum(1)[:, None] * u
        dD = p[:, 5:6] * D; k = 1 / (1 - dD / C); return s.X0 + D * u, (s.V0 + D * w + dD * u) * (2 - k) ** -1 if False else s.V0 + D * w + dD * u, D[:, 0]
    def sky(s, p, mjd, ob):
        """Unit vectors (n, T, 3). ob: observer (T, 3), heliocentric."""
        X, V, D = s.state(p); lt = np.tile(D[:, None] / C, (1, len(mjd)))
        for _ in range(3): Y = kepler(X, V, mjd[None] - s.t0 + D[:, None] / C - lt) - ob[None]; L = np.linalg.norm(Y, axis=2); lt = L / C
        return Y / L[..., None]


def observer(mjd): return A.earth(mjd)[0].reshape(-1, 3) + A.topo('ztf', tuple(mjd))


@njit(fastmath=True)
def pick(M, x, y):
    n, T = x.shape; o = np.zeros((n, T), np.float32); H = M.shape[1]
    for i in range(n):
        for t in range(T):
            a, b = int(np.floor(x[i, t])), int(np.floor(y[i, t]))
            if 0 <= a < H - 1 and 0 <= b < H - 1:
                f, g = x[i, t] - a, y[i, t] - b; o[i, t] = (1 - g) * ((1 - f) * M[t, b, a] + f * M[t, b, a + 1]) + g * ((1 - f) * M[t, b + 1, a] + f * M[t, b + 1, a + 1])
    return o


class Images:
    """Matched-filter maps on tangent grids (1 arcsec) around the middle of the allowed places."""
    def __init__(s, rows, P, cloud, extra=70):
        t = np.array([r['mjd'] for r in rows]); ob = observer(t); U = P.sky(cloud[:400], t, ob); m = np.median(U, 0); m /= np.linalg.norm(m, axis=1)[:, None]
        ra, de = np.arctan2(m[:, 1], m[:, 0]), np.arcsin(m[:, 2]); e = np.stack([-np.sin(ra), np.cos(ra), 0 * ra], 1); q = np.cross(m, e); sp = np.abs(np.stack([(U * e).sum(2), (U * q).sum(2)])).max((0, 1)) / AS
        def one(i):
            h = int(min(sp[i], 300) + extra)
            try: v = Z.load(rows[i], math.degrees(ra[i]) % 360, math.degrees(de[i]), h)
            except Exception as x: return None
            psi, phi = v; s1 = psi / np.sqrt(np.maximum(phi, 1e-12)); g = phi > 0
            if g.mean() < .2: return None
            nn = max(1.4826 * np.median(abs(s1[g])), 1); b = abs(s1 / nn) > 6; psi[b] = 0; phi[b] = 0; return psi / nn ** 2, phi / nn ** 2, h
        with cf.ThreadPoolExecutor(4) as ex: z = list(ex.map(one, range(len(rows))))
        k = [i for i in range(len(rows)) if z[i]]; H = max((z[i][2] for i in k), default=1); s.H = H; s.psi, s.phi = (np.stack([np.pad(z[i][j], H - z[i][2]) for i in k]) if k else np.zeros((0, 3, 3), 'f4') for j in (0, 1))
        s.t, s.ob, s.m, s.e, s.q = t[k], ob[k], m[k], e[k], q[k]; s.rows = [rows[i] for i in k]; s.spread = float(np.median(sp)); s.lost = len(rows) - len(k)
    def xy(s, P, p):
        U = P.sky(p, s.t, s.ob); w = np.einsum('ntk,tk->nt', U, s.m); return np.einsum('ntk,tk->nt', U, s.e) / w / AS, np.einsum('ntk,tk->nt', U, s.q) / w / AS
    def sums(s, P, p, dx=0., dy=0.):
        x, y = s.xy(P, p); return pick(s.psi, x + dx + s.H, y + dy + s.H), pick(s.phi, x + dx + s.H, y + dy + s.H)
    def z(s, P, p, dx=0., dy=0.):
        a, b = s.sums(P, p, dx, dy); a, b = a.sum(1), b.sum(1); return np.where(b > 0, a / np.sqrt(np.maximum(b, 1e-9)), 0), a, b


def sample(P, im, start, steps=1200, seed=0, log=print):
    o = P.o; rng = np.random.default_rng(seed); W = 96
    def lp(p):
        X, V, D = P.state(p); r = np.linalg.norm(X, axis=1); ok = (r > o.get('smin', 5)) & (r < o.get('smax', 120)) & ((V * V).sum(1) < .98 * 2 * GM / r); L = np.full(len(p), -np.inf); zz = np.zeros(len(p))
        if ok.any():
            q = p[ok]; A_ = [i.sums(P, q) for i in im]; a = sum(v[0].sum(1) for v in A_); b = sum(v[1].sum(1) for v in A_); z = np.where(b > 0, a / np.sqrt(np.maximum(b, 1e-9)), 0); zz[ok] = z
            L[ok] = np.maximum(z, 0) ** 2 / 2 - ((q[:, :2] - o.get('p0', [0, 0])) ** 2).sum(1) / 2 / o['epos'] ** 2 - ((q[:, 2:4] - [o['mura'], o['mudec']]) ** 2).sum(1) / 2 / o['evel'] ** 2 + 3 * (q[:, 4] + .5 * np.log(r[ok]))      # flat in velocity inside the escape sphere
        return L, zz
    l, z = lp(start); k = np.argsort(-l); k = k[np.isfinite(l[k])][:max(W, len(l) // 20)]; k = rng.choice(k, W, replace=len(k) < W); x = start[k] + rng.normal(size=(W, 6)) * [.2, .2, .01, .01, .002, 1e-6]; l, z = lp(x); ch = []; zc = []
    for s in range(steps):
        for h in (0, 1):
            a, b = np.arange(h, W, 2), np.arange(1 - h, W, 2); m = len(a)
            if s % 2: j = np.argsort(rng.random((m, m)), 1)[:, :2]; n = x[a] + rng.choice([1., .7, .3], (m, 1)) * (x[b[j[:, 0]]] - x[b[j[:, 1]]]) + rng.normal(size=(m, 6)) * [.02, .02, .001, .001, 1e-4, 1e-8]; q = 0.
            else: g = (rng.random(m) + 1) ** 2 / 2; y = x[b[rng.integers(m, size=m)]]; n = y + g[:, None] * (x[a] - y); q = 5 * np.log(g)
            nl, nz = lp(n); u = np.log(rng.random(m)) < nl + q - l[a]; x[a[u]] = n[u]; l[a[u]] = nl[u]; z[a[u]] = nz[u]
        if s >= steps // 3 and s % 4 == 0: ch.append(x.copy()); zc.append(z.copy())
    return np.concatenate(ch), np.concatenate(zc)


def elements(P, ch):
    E = []
    for X, V, D in zip(*P.state(ch[::max(1, len(ch) // 400)])):
        try: e = A.state_to_elements(X, V, P.t0 - D / C); E.append([e[k] for k in ('a', 'e', 'i', 'node', 'peri', 'M')] + [np.linalg.norm(X), D])
        except ValueError: pass
    q = np.percentile(np.array(E), [16, 50, 84], axis=0); return {k: [round(float(v), 3) for v in q[:, j]] for j, k in enumerate(('a', 'e', 'i', 'node', 'peri', 'M', 'r', 'delta'))}


def main():
    o = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); W = [float(v) for v in sys.argv[3:]] or [13, 25, 45, 75]; P = Path(o); rng = np.random.default_rng(1); T0 = time.time()
    log = lambda *a: (print(f'{time.time() - T0:5.0f}s', *a, flush=True)); n = 60000
    s = np.c_[rng.normal(0, o['epos'], (n, 2)) + o.get('p0', [0, 0]), rng.normal(0, 1, (n, 2)) * o['evel'] + [o['mura'], o['mudec']], np.log(rng.uniform(o['dist'] * o.get('dlo', .6), o['dist'] * 1.6, n)), rng.normal(0, 3e-3, n) / o['dist']]
    X, V, D = P.state(s); r = np.linalg.norm(X, axis=1); s = s[(V * V).sum(1) < 1.9 * GM / r]; log(len(s), 'starting orbits'); im = []; last = 0.; res = []
    el = lambda c: A.state_to_elements(*[v[0] for v in P.state(c)[:2]], P.t0 - math.exp(c[0, 4]) / C)
    for w in W:
        f = f'{out}/list_{last:.0f}_{w:.0f}.pkl'; mid = np.median(s if last == 0 else ch, 0)[None]
        if last == 0: mid[0, 4] = math.log(o['dist']); mid[0, 5] = 0
        else: mid = ch[[np.argmin((((ch - np.median(ch, 0)) / ch.std(0)) ** 2).sum(1))]]
        if os.path.exists(f): rows = pickle.load(open(f, 'rb'))
        else:
            rows = A.ztf_irsa(el(mid), P.t0 - w, P.t0 - last) + (A.ztf_irsa(el(mid), P.t0 + last, P.t0 + w) if last else A.ztf_irsa(el(mid), P.t0, P.t0 + w)); pickle.dump(rows, open(f, 'wb'))
        I = Images(rows, P, s if last == 0 else ch); log(f'window {last:.0f} to {w:.0f} d: {len(rows)} images, {len(I.t)} usable, half-width of the allowed places {I.spread:.1f}"')
        rec = dict(window=[last, w], images=len(I.t), halfwidth=I.spread)
        if last and len(I.t):
            z, a, b = I.z(P, ch); k = rng.choice(len(ch), 3000); zp = z; ph = rng.uniform(0, 2 * np.pi, 300); rr = rng.uniform(15, 60, 300)
            q = ch[k]; null = np.array([I.z(P, q, u * math.cos(v), u * math.sin(v))[0].max() for u, v in zip(rr, ph)]); zz = I.z(P, q)[0]
            rec.update(new_only_best=float(zz.max()), new_only_median=float(np.median(zz)), null_max=float(null.max()), null_median=float(np.median(null)), p=float((null >= zz.max()).mean())); log(f'  NEW images only, at the predicted places: best S/N {zz.max():.1f}, median over orbits {np.median(zz):.1f}. 300 shifted places: median {np.median(null):.1f}, largest {null.max():.1f}, p = {rec["p"]:.3f}')
        im.append(I)
        if last == 0:
            b = [];
            for _ in range(1): z = np.concatenate([I.z(P, s[i:i + 2000])[0] for i in range(0, len(s), 2000)]); log('  best starting orbit S/N', round(float(z.max()), 1))
            start = s[np.argsort(-z)[:3000]]
        else: start = ch[rng.choice(len(ch), 6000)]
        ch, zc = sample(P, im, start); i = zc.argmax(); a = sum(q.sums(P, ch[[i]])[0].sum() for q in im); b = sum(q.sums(P, ch[[i]])[1].sum() for q in im); e = elements(P, ch)
        rec.update(z_all=float(zc.max()), z_median=float(np.median(zc)), rmag=float(Z.ZP0 - 2.5 * math.log10(max(a / b, 1e-9))), elements=e, best=ch[i].tolist()); res.append(rec); log(f'  all images: S/N {zc.max():.1f}, r {rec["rmag"]:.2f}, orbit', json.dumps(e))
        json.dump(dict(start=o, windows=res), open(f'{out}/arc.json', 'w'), indent=1); pickle.dump(dict(start=o, chain=ch, z=zc), open(f'{out}/chain_{w:.0f}.pkl', 'wb')); last = w
if __name__ == '__main__': main()
