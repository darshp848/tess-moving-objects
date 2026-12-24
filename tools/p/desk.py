"""All-pairs linker. Orbits of track A on a grid of distance and radial speed are carried to every other sector; pairs that a bound orbit can
join are fitted with tools/c/link.py's model and judged by its verdict.

nodes(A, S)   predictions of A's orbit grid in the sectors S (mid time, half length)
screen(...)   linear chi-square of many B tracks against the grid; the curvature between grid points is added to the errors
quick(A, B)   link.lm from the best grid points -> same dict as link.fit"""
import sys
from pathlib import Path
import numpy as np
from numba import njit
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lite import link, ephem, known
GM, PT, PP, MASS, AS = link.GM, link.PT, link.PP, link.MASS, link.AS
NG, NV = 40, 11; G = np.linspace(1 / 4.4, 1 / 140, NG) if 0 else 1 / np.geomspace(4.3, 150, NG); FV = np.linspace(-.95, .95, NV); K0 = np.sqrt(60 / 144)      # two nodes at +-K0 half lengths give the least-squares line of a parabola
STAGE = 400.
LIM = 30.     # worst right pair in test_screen.py: 13.7


@njit(cache=True, error_model='numpy')
def grid(q, F, o0, t0, tA, oA, yA, ts, obs, tg0, P, M, G, FV, sp, sv, vs, xs, glo, ghi):
    """p for every grid point fitted to A's line, predictions (point, variant, time, 3), and whether the orbit is bound."""
    ng, nv = G.size, FV.size; n = ng * nv; out = np.full((n, 5, ts.size, 3), np.nan); par = np.zeros((n, 6)); ok = np.zeros(n, np.bool_); h = tA[1] - tA[0]; tm = (tA[0] + tA[1]) / 2 - t0
    for i in range(ng):
        for j in range(nv):
            c = i * nv + j; p = np.zeros(6); p[4] = G[i]; par[c, 4] = G[i]
            if G[i] < glo or G[i] > ghi: continue
            p[5] = FV[j] * np.sqrt(2 * link_GM * G[i]) * G[i]
            for it in range(4):
                u = link.model(p, F, o0, t0, tA, oA, tg0, P, M)
                for k in range(2):
                    a = yA[0, k] - (u[0] @ F[k]) / (u[0] @ F[2]); b = yA[1, k] - (u[1] @ F[k]) / (u[1] @ F[2]); r = (b - a) / h; p[2 + k] += r; p[k] += (a + b) / 2 - r * tm
            par[c] = p; v2 = 0.; r2 = 0.
            for k in range(3):
                e = p[0] * F[0, k] + p[1] * F[1, k] + F[2, k]; x = o0[k] + e / p[4] - xs[k]; v = (p[2] * F[0, k] + p[3] * F[1, k] + p[5] * e) / p[4] - vs[k]; v2 += v * v; r2 += x * x
            if v2 * np.sqrt(r2) / (2 * link_GM) > 1.15: continue
            ok[c] = True
            for m in range(5):
                w = p.copy()
                if m in (1, 2): w[m - 1] += sp
                if m in (3, 4): w[m - 1] += sv
                out[c, m] = link.model(w, F, o0, t0, ts, obs, tg0, P, M)
    return par, ok, out


link_GM = link.GM


class Src:
    """Track A with its orbit grid carried to the sectors (dict sector -> (start, stop))."""
    def __init__(self, tr, sect, lim=None):
        L = tr['line']; self.tr = tr; self.F = link.frame_at(L['ra'], L['dec']); tm = (L['start'] + L['stop']) / 2; self.t0 = float(np.round(tm - PT[0]) + PT[0]); self.o0 = ephem.tess([self.t0])[0]; hl = (L['stop'] - L['start']) / 2
        tA = tm + np.array([-K0, K0]) * hl; r = np.array([L['rate_ra'], L['rate_dec']]) / AS; yA = np.array([-K0, K0])[:, None] * hl * r; self.S = sorted(sect)
        ts = np.concatenate([[sum(sect[s]) / 2 + q * (sect[s][1] - sect[s][0]) / 2 for q in (-K0, K0)] for s in self.S]); k = int(round(self.t0 - PT[0])); self.sp, self.sv = L['sigma_pos'] / AS, L['sigma_rate'] / AS; self.ts = ts
        self.par, self.ok, self.U = grid(None, self.F, self.o0, self.t0, tA, ephem.tess(tA), yA, ts, ephem.tess(ts), PT[0], PP, MASS, G, FV, self.sp, self.sv, (PP[k + 1, 0] - PP[k - 1, 0]) / 2, PP[k, 0], *((0., 9.) if lim is None else (np.exp(-lim) / tr['delta'], np.exp(lim) / tr['delta'])))       # lim: largest |ln(distance / fitted distance)| kept

    def reach(self, sector, u):
        """Smallest angle (deg) between the CCD centre u and any grid orbit at mid-sector."""
        j = 2 * self.S.index(sector); return float(np.degrees(np.arccos(min(1., np.nanmax(np.where(self.ok, self.U[:, 0, j] @ u, -1.))))))

    def at(self, sector, f):
        """Mean and precision matrices of (position, rate) in the tangent plane f of one CCD, for the grid points near it."""
        j = 2 * self.S.index(sector); U = self.U[:, :, j:j + 2]; h = self.ts[j + 1] - self.ts[j]; z = U @ f[2]; z = np.where(z > .5, z, np.nan); Y = np.stack([U @ f[0] / z, U @ f[1] / z], -1); D = np.concatenate([Y.mean(2), (Y[:, :, 1] - Y[:, :, 0]) / h], -1)      # n, 5, 4
        m = D[:, 0]; J = (D[:, 1:] - m[:, None])                                     # n, 4, 4: one-sigma steps of A
        g = m.reshape(NG, NV, 4); a = np.full(g.shape, np.nan); b = a.copy(); ca = a.copy(); cb = a.copy()
        a[1:-1] = (g[2:] - g[:-2]) / 2; ca[1:-1] = g[2:] - 2 * g[1:-1] + g[:-2]; b[:, 1:-1] = (g[:, 2:] - g[:, :-2]) / 2; cb[:, 1:-1] = g[:, 2:] - 2 * g[:, 1:-1] + g[:, :-2]
        def edge(v, c, ax):      # at the rim of the bound region use the neighbour that exists
            f1 = np.roll(g, -1, ax) - g; f2 = g - np.roll(g, 1, ax); s = [slice(None)] * 2; s[ax] = -1; f1[tuple(s)] = np.nan; s[ax] = 0; f2[tuple(s)] = np.nan
            v = np.where(np.isfinite(v), v, np.where(np.isfinite(f1), f1, f2)); return np.nan_to_num(v), np.where(np.isfinite(c), c, .3 * np.nan_to_num(v))
        a, ca = edge(a, ca, 0); b, cb = edge(b, cb, 1); T = np.stack([a.reshape(-1, 4), b.reshape(-1, 4)], 1); cv = .15 * np.stack([ca.reshape(-1, 4), cb.reshape(-1, 4)], 1); good = self.ok & np.isfinite(D).all((1, 2)); return np.where(good)[0], m[good], J[good], T[good], cv[good]


def precision(at, sig):
    """Inverse covariance per grid point: A's errors + B's errors + 0.45 grid step along both grid directions + curvature."""
    i, m, J, T, cv = at; V = np.einsum('nki,nkj->nij', J, J) + .2 * np.einsum('nki,nkj->nij', T, T) + np.einsum('nki,nkj->nij', cv, cv) + np.diag(np.r_[[(sig[0] / AS)**2 + (15 / AS)**2] * 2, [(sig[1] / AS)**2 + (.2 / AS)**2] * 2]); return np.linalg.inv(V)


def obs(line, f):
    """(position, rate) of straight tracks in the plane f. line: arrays ra, dec, rates."""
    h = K0 * (line['stop'] - line['start']) / 2; o = []
    u0 = link.unit(line['ra'], line['dec']); r, d = np.radians(line['ra']), np.radians(line['dec']); e = np.stack([-np.sin(r), np.cos(r), 0 * r], -1); q = np.stack([-np.sin(d) * np.cos(r), -np.sin(d) * np.sin(r), np.cos(d)], -1)
    for s in (-h, h):
        u = u0 + s * (np.asarray(line['rate_ra'])[..., None] * e + np.asarray(line['rate_dec'])[..., None] * q) / AS; z = u @ f[2]; o.append(np.stack([u @ f[0] / z, u @ f[1] / z], -1))
    return np.concatenate([(o[0] + o[1]) / 2, (o[1] - o[0]) / (2 * h)], -1)


def chi(at, W, Y):
    """Screen chi-square, (B tracks, grid points)."""
    d = Y[:, None] - at[1][None]; return np.einsum('bni,nij,bnj->bn', d, W, d, optimize=True)


def quick(src, tb, order, ntry=4):
    """Fit from the best grid points. Returns link.fit's dict (or None)."""
    from scipy.stats import chi2
    ta = src.tr; D = link.Data([ta, tb]) if ta['line']['start'] < tb['line']['start'] else None
    if D is None: return link.fit([ta, tb])
    best = None; used = []
    for k in order:
        c = divmod(int(k), NV)
        if any(abs(c[0] - u[0]) < 2 and abs(c[1] - u[1]) < 2 for u in used): continue
        used.append(c); p0 = src.par[k]
        try:
            p, c2, cov = fast_lm(D, p0.copy(), 4)
            if 5 < c2 < STAGE: p, c2, cov = fast_lm(D, p, 15)          # hopeless pairs stop after four steps (test_stage.py)
        except np.linalg.LinAlgError: continue
        if best is None or c2 < best[1]: best = p, c2, cov
        if best[1] < 5 or len(used) >= ntry: break
    if best is None: return None
    p, c, cov = best; dof = D.ndata - 5; return dict(chi2=float(c), dof=dof, prob=float(chi2.sf(c, dof)), sigma_r=float(np.sqrt(cov[4, 4]) / p[4]**2), **{k: float(v) for k, v in link.elements(D, p).items()}, par=p.tolist(), t0=D.t0)


# ------------------------------------------------------------------ compiled copy of link.lm for two straight tracks
@njit(cache=True, error_model='numpy')
def _res(p, F, o0, t0, t, ob, Y, FR, WW, tg0, P, M, sun, sv):
    n = t.size // 2; u = link.model(p, F, o0, t0, t, ob, tg0, P, M); r = np.empty(10); j = 0
    for i in range(2):
        for a in range(2):
            for c in range(2):
                s = 0.
                for k in range(n):
                    m = i * n + k; z = max(u[m, 0] * FR[i, 2, 0] + u[m, 1] * FR[i, 2, 1] + u[m, 2] * FR[i, 2, 2], .1); s += WW[i, a, k] * ((u[m, 0] * FR[i, c, 0] + u[m, 1] * FR[i, c, 1] + u[m, 2] * FR[i, c, 2]) / z - Y[m, c])
                r[j] = s; j += 1
    vesc = np.sqrt(2 * link_GM * p[4]); v2 = 0.; x2 = 0.
    for k in range(3): e = p[0] * F[0, k] + p[1] * F[1, k] + F[2, k]; x = o0[k] + e / p[4] - sun[k]; v = (p[2] * F[0, k] + p[3] * F[1, k] + p[5] * e) / p[4] - sv[k]; v2 += v * v; x2 += x * x
    r[8] = p[5] / (vesc * p[4]); r[9] = 100 * max(0., v2 * np.sqrt(x2) / (2 * link_GM) - .98); return r


@njit(cache=True, error_model='numpy')
def _lm(p, iters, step, F, o0, t0, t, ob, Y, FR, WW, tg0, P, M, sun, sv):
    a = (F, o0, t0, t, ob, Y, FR, WW, tg0, P, M, sun, sv); lam = 1e-3; r = _res(p, *a); c = (r * r).sum(); A = np.eye(6)
    for _ in range(iters):
        J = np.empty((10, 6))
        for k in range(6): q = p.copy(); q[k] += step[k]; J[:, k] = (_res(q, *a) - r) / step[k]
        A = J.T @ J; g = J.T @ r; done = False; moved = False
        for _ in range(8):
            B = A + 1e-30 * np.eye(6)
            for k in range(6): B[k, k] += lam * A[k, k]
            q = p - np.linalg.solve(B, g)
            if 1 / 2000 < q[4] < 1 / 1.5 and abs(q[5]) < .05 and max(abs(q[2]), abs(q[3])) < .1:
                rq = _res(q, *a); cq = (rq * rq).sum()
                if np.isfinite(cq) and cq < c: done = c - cq < 1e-3; p = q; r = rq; c = cq; lam /= 10; moved = True; break
            lam *= 6
        if not moved or done: break
    return p, c, A


def fast_lm(D, p, iters=25):
    if not hasattr(D, 'pk'): k = int(round(D.t0 - PT[0])); D.pk = (D.F, D.o0, D.t0, D.t, D.obs, D.Y, np.stack([f for _, f in D.W]), np.stack([w for w, _ in D.W]), PT[0], PP, MASS, PP[k, 0], (PP[k + 1, 0] - PP[k - 1, 0]) / 2)
    p, c, A = _lm(p, iters, link.STEP, *D.pk); return p, c, np.linalg.pinv(A)
