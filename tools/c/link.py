"""Do two (or more) TESS tracks fit one distant orbit?

A track is a set of positions from ONE sector. Input JSON, a list of tracks:
  {"id": "...", "sector": 19, "points": [[jd_tdb, ra_deg, dec_deg, sigma_arcsec], ...]}
or, when only a straight line was fitted between two times,
  {"id": "...", "sector": 19, "line": {"start": jd, "stop": jd, "ra": , "dec": ,
     "rate_ra": , "rate_dec": , "sigma_pos": , "sigma_rate": }}
  (position at mid time in deg; rates in arcsec/day, rate_ra includes cos dec; 1-sigma errors
  in arcsec and arcsec/day). The model orbit is then reduced to a straight line in the same way.

Times are barycentric dynamical time (TDB) at the spacecraft. Positions are relative to the
catalogue stars (ICRF), as a WCS fitted to stars gives.

Model: state vector at the mid time of the first track, moved with the Sun and the four giant
planets, seen from TESS's own position with light time. Six parameters. One weak prior keeps the
radial speed near bound values, and a steep wall keeps the orbit bound (e < 1).
"""
import argparse, itertools, json, sys
import numpy as np
from numba import njit
try:
    from . import ephem
except ImportError:
    import ephem

GM, MASS, PT, PP = ephem.GM_SUN, ephem.MASS, ephem.PT, ephem.PP
C = 173.144632674
AS = 180 / np.pi * 3600
H = 8                                    # integration step in days (even; planet grid is 1 d)


@njit(cache=True, error_model='numpy')
def _acc(x, k, P, M, a):
    a[:] = 0
    for j in range(M.size):
        d0, d1, d2 = P[k, j, 0] - x[0], P[k, j, 1] - x[1], P[k, j, 2] - x[2]
        r2 = d0 * d0 + d1 * d1 + d2 * d2 + 1e-7       # tiny softening, no effect beyond 1 au
        w = GM * M[j] / (r2 * np.sqrt(r2))
        a[0] += w * d0; a[1] += w * d1; a[2] += w * d2


@njit(cache=True, error_model='numpy')
def propagate(x0, v0, t0, ts, t_grid0, P, M):
    """Positions and velocities at times ts. RK4 outward from t0, which must be on the 1 d grid."""
    n = ts.size
    out = np.empty((n, 6))
    a = np.empty(3); b = np.empty(3); c = np.empty(3); d = np.empty(3)
    k0 = int(round(t0 - t_grid0))
    for sgn in (1, -1):
        x = x0.copy(); v = v0.copy(); k = k0
        todo = 0; far = 0.0
        for i in range(n):
            u = (ts[i] - t_grid0 - k0) * sgn
            if (sgn == 1 and u >= 0) or (sgn == -1 and u > 0):
                todo += 1
                far = max(far, u)
        if todo == 0:
            continue
        h = float(H * sgn)
        s = 0.0
        while s <= far:
            _acc(x, k, P, M, a)
            x2 = x + h / 2 * v; v2 = v + h / 2 * a
            _acc(x2, k + H // 2 * sgn, P, M, b)
            x3 = x + h / 2 * v2; v3 = v + h / 2 * b
            _acc(x3, k + H // 2 * sgn, P, M, c)
            x4 = x + h * v3; v4 = v + h * c
            _acc(x4, k + H * sgn, P, M, d)
            xn = x + h / 6 * (v + 2 * v2 + 2 * v3 + v4)
            vn = v + h / 6 * (a + 2 * b + 2 * c + d)
            for i in range(n):
                u = (ts[i] - t_grid0 - k0) * sgn
                if u >= s and u < s + H and ((sgn == 1) or u > 0):
                    q = (u - s) / H
                    for j in range(3):
                        out[i, j] = ((1 + 2 * q) * (1 - q) ** 2 * x[j] + q * (1 - q) ** 2 * h * v[j]
                                     + q * q * (3 - 2 * q) * xn[j] + q * q * (q - 1) * h * vn[j])
                        out[i, 3 + j] = v[j] + q * (vn[j] - v[j])
            x = xn; v = vn; k += H * sgn; s += H
    return out


@njit(cache=True, error_model='numpy')
def model(p, frame, obs0, t0, ts, obs, tg0, P, M):
    """p = tangent-plane a, b [rad], da, db [rad/d], g = 1/rho, gd = rhodot/rho at t0.
    `frame` rows: east, north, line of sight. Returns unit vectors (ICRF) from the spacecraft."""
    rho = 1 / p[4]
    x = np.empty(3); v = np.empty(3)
    for i in range(3):
        u = p[0] * frame[0, i] + p[1] * frame[1, i] + frame[2, i]
        x[i] = obs0[i] + rho * u
        v[i] = rho * (p[2] * frame[0, i] + p[3] * frame[1, i]) + rho * p[5] * u
    n = ts.size
    te = ts - rho / C
    X = propagate(x, v, t0, te, tg0, P, M)
    D = np.empty((n, 3))
    for i in range(n):
        dt = 0.0
        for it in range(3):                              # light time: a shift of minutes to an hour
            for j in range(3):
                D[i, j] = X[i, j] + dt * X[i, 3 + j] - obs[i, j]
            dt = ts[i] - np.sqrt((D[i] ** 2).sum()) / C - te[i]
    # the state is at t0 in the object's own time; the offset of the start is absorbed by the fit
    for i in range(n):
        D[i] /= np.sqrt((D[i] ** 2).sum())
    return D


def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], -1)


def frame_at(ra, dec):
    r, d = np.radians(ra), np.radians(dec)
    return np.array([[-np.sin(r), np.cos(r), 0],
                     [-np.sin(d) * np.cos(r), -np.sin(d) * np.sin(r), np.cos(d)],
                     [np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]])


def plane(u, f):
    """Tangent-plane offsets; directions 84 deg or more away are held at a large finite value."""
    return np.stack([u @ f[0], u @ f[1]], 1) / np.maximum(u @ f[2], .1)[:, None]


NLINE = 9


class Data:
    """Stacks tracks. Each track keeps its own tangent plane, so any separation is allowed."""

    def __init__(self, tracks):
        t = []
        self.tracks = tracks
        first = tracks[0]
        if "line" in first:
            ra0, dec0 = first["line"]["ra"], first["line"]["dec"]
            tm = (first["line"]["start"] + first["line"]["stop"]) / 2
        else:
            q = np.array(first["points"], float)
            j = np.argmin(abs(q[:, 0] - q[:, 0].mean()))
            ra0, dec0, tm = q[j, 1], q[j, 2], q[j, 0]
        self.F = frame_at(ra0, dec0)
        self.t0 = float(np.round(tm - PT[0]) + PT[0])
        W, Y, base, self.slices = [], [], 0, []
        for tr in tracks:
            if "line" in tr:
                L = tr["line"]
                tt = np.linspace(L["start"], L["stop"], NLINE)
                f = frame_at(L["ra"], L["dec"])
                y = (tt - tt.mean())[:, None] * np.array([[L["rate_ra"], L["rate_dec"]]]) / AS
                A = np.linalg.pinv(np.stack([np.ones(NLINE), tt - tt.mean()], 1))
                w = np.stack([A[0] / (L["sigma_pos"] / AS), A[1] / (L["sigma_rate"] / AS)])
            else:
                q = np.array(tr["points"], float)
                q = q[np.argsort(q[:, 0])]
                m = len(q) // 2
                tt, f = q[:, 0], frame_at(q[m, 1], q[m, 2])
                y = plane(unit(q[:, 1], q[:, 2]), f)
                w = np.diag(AS / q[:, 3])
            t.append(tt); Y.append(y); W.append((w, f)); self.slices.append(slice(base, base + len(tt)))
            base += len(tt)
        self.t, self.Y, self.W = np.concatenate(t), np.concatenate(Y), W
        self.obs = ephem.tess(self.t)
        self.o0 = ephem.tess([self.t0])[0]
        self.ndata = sum(2 * w.shape[0] for w, _ in W)

    def pred(self, p, only=None):
        if only is not None:
            s = self.slices[only]
            return plane(model(p, self.F, self.o0, self.t0, self.t[s], self.obs[s], PT[0], PP, MASS), self.W[only][1])
        u = model(p, self.F, self.o0, self.t0, self.t, self.obs, PT[0], PP, MASS)
        return np.concatenate([plane(u[s], f) for (_, f), s in zip(self.W, self.slices)])

    def white(self, d, which=None):
        out = []
        for i, ((w, _), s) in enumerate(zip(self.W, self.slices)):
            if which is None or i == which:
                out.append((w @ d[s]).ravel())
        return np.concatenate(out)

    def res(self, p):
        r = self.white(self.pred(p) - self.Y)
        vesc = np.sqrt(2 * GM * p[4])                      # AU/d at about this distance
        k = int(round(self.t0 - PT[0]))
        u = p[0] * self.F[0] + p[1] * self.F[1] + self.F[2]
        x = self.o0 + u / p[4] - PP[k, 0]
        v = (p[2] * self.F[0] + p[3] * self.F[1] + p[5] * u) / p[4] - (PP[k + 1, 0] - PP[k - 1, 0]) / 2
        over = (v @ v) * np.linalg.norm(x) / (2 * GM) - 0.98          # > 0.02 means unbound
        return np.r_[r, p[5] / (vesc * p[4]), 100 * max(0.0, over)]


STEP = np.array([1e-6, 1e-6, 1e-7, 1e-7, 1e-5, 1e-7])


def lm(D, p, iters=25):
    lam = 1e-3
    r = D.res(p); c = r @ r
    for _ in range(iters):
        Jm = np.stack([(D.res(p + np.eye(6)[k] * STEP[k]) - r) / STEP[k] for k in range(6)], 1)
        A, g = Jm.T @ Jm, Jm.T @ r
        done = False
        for _ in range(8):
            dp = -np.linalg.solve(A + lam * np.diag(np.diag(A)) + 1e-30 * np.eye(6), g)
            q = p + dp
            if 1 / 2000 < q[4] < 1 / 1.5 and abs(q[5]) < .05 and np.abs(q[2:4]).max() < .1:
                rq = D.res(q); cq = rq @ rq
                if np.isfinite(cq) and cq < c:
                    done = c - cq < 1e-3
                    p, r, c, lam = q, rq, cq, lam / 10
                    break
            lam *= 6
        else:
            break
        if done:
            break
    return p, c, np.linalg.pinv(Jm.T @ Jm)


def elements(D, p):
    rho = 1 / p[4]
    u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]
    x = D.o0 + rho * u
    v = rho * (p[2] * D.F[0] + p[3] * D.F[1]) + rho * p[5] * u
    k = int(round(D.t0 - PT[0]))
    x = x - PP[k, 0]; v = v - (PP[k + 1, 0] - PP[k - 1, 0]) / 2
    r = np.linalg.norm(x); h = np.cross(x, v)
    E = v @ v / 2 - GM / r
    ev = np.cross(v, h) / GM - x / r
    e = np.linalg.norm(ev); eps = np.radians(23.4392911)
    hz = h[2] * np.cos(eps) - h[1] * np.sin(eps)
    return dict(r=r, rho=rho * np.linalg.norm(u), a=-GM / 2 / E, e=e, q=(h @ h) / GM / (1 + e),
                i=np.degrees(np.arccos(hz / np.linalg.norm(h))))


RHO = np.geomspace(4.6, 130, 24)


def starts(D, idx=0):
    """Starting orbits: for each distance and radial speed, the state that matches track idx."""
    s = D.slices[idx]; t = D.t[s]
    for rho in RHO:
        for f in (-.75, -.5, -.25, 0, .25, .5, .75):
            g = 1 / rho
            p = np.array([D.Y[s][:, 0].mean(), D.Y[s][:, 1].mean(), 0, 0, g, f * np.sqrt(2 * GM * g) * g])
            A = np.stack([np.ones(len(t)), t - D.t0], 1)
            for _ in range(3):                              # linear in the first four parameters
                d = D.Y[s] - D.pred(p, idx)
                k = np.linalg.lstsq(A, d, rcond=None)[0]
                p[:2] += k[0]; p[2:4] += k[1]
            yield p


def fit(tracks, nbest=6):
    """Best single orbit for the tracks. Returns a dict, or None if nothing converged."""
    from scipy.stats import chi2
    D = Data(sorted(tracks, key=lambda q: q["line"]["start"] if "line" in q else q["points"][0][0]))
    P0 = []
    for p in starts(D):
        r = D.res(p)
        if np.isfinite(r).all():
            P0.append((r @ r, p))
    P0.sort(key=lambda q: q[0])
    best = None
    for c, p in P0[:nbest] + P0[nbest:nbest * 4:4]:
        if best is not None and best[1] < D.ndata - 5:
            break
        try:
            p, c, cov = lm(D, p)
        except np.linalg.LinAlgError:
            continue
        if best is None or c < best[1]:
            best = (p, c, cov)
    if best is None:
        return None
    p, c, cov = best
    dof = D.ndata + 1 - 6
    el = elements(D, p)
    rms = [float(np.sqrt(np.mean((D.white(D.pred(p) - D.Y, i)) ** 2))) for i in range(len(tracks))]
    return dict(chi2=float(c), dof=dof, prob=float(chi2.sf(c, dof)), rms_sigma=rms,
                sigma_r=float(np.sqrt(cov[4, 4]) / p[4] ** 2), **{k: float(v) for k, v in el.items()},
                par=p.tolist(), t0=D.t0)


# A link needs all of these. Fixed on 24 Dec 2026 before the wrong-pair test was run.
P_MIN, E_MAX, R_MIN, R_MAX = 1e-3, 1.0, 5.0, 150.0


def verdict(f):
    if f is None:
        return "no fit"
    if f["prob"] < P_MIN:
        return "no: bad fit"
    if not f["e"] < E_MAX:
        return "no: unbound"
    if not R_MIN < f["r"] < R_MAX:
        return "no: distance"
    return "LINK"


def predict(track, times, n=400, seed=0):
    """Where one track may be at other times: draws bound orbits that fit it.
    Returns (n_ok, len(times), 2) ra, dec in degrees. Distance is drawn log-uniform 5-60 au."""
    rng = np.random.default_rng(seed)
    D = Data([track]); s = D.slices[0]
    A = np.stack([np.ones(len(D.t)), D.t - D.t0], 1)
    ts = np.asarray(times, float); obs = ephem.tess(ts); out, dist = [], []
    from scipy.stats import chi2
    lim = chi2.isf(P_MIN, D.ndata)
    for _ in range(n):
        g = 1 / np.exp(rng.uniform(np.log(5), np.log(60)))
        p = np.array([0, 0, 0, 0, g, rng.uniform(-1, 1) * np.sqrt(2 * GM * g) * g])
        for _ in range(3):
            k = np.linalg.lstsq(A, D.Y - D.pred(p), rcond=None)[0]; p[:2] += k[0]; p[2:4] += k[1]
        r = D.res(p)[:-2]
        if r @ r > lim or elements(D, p)["e"] >= 1:
            continue
        u = model(p, D.F, D.o0, D.t0, ts, obs, PT[0], PP, MASS)
        out.append(np.stack([np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360, np.degrees(np.arcsin(u[:, 2]))], 1))
        dist.append(1 / g)
    return np.array(out), np.array(dist)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tracks", help="JSON file with a list of tracks")
    ap.add_argument("--all", action="store_true", help="print pairs that do not link as well")
    a = ap.parse_args()
    T = json.load(open(a.tracks))
    n = 0
    for x, y in itertools.combinations(T, 2):
        if x["sector"] == y["sector"]:
            continue
        n += 1
        f = fit([x, y])
        v = verdict(f)
        if v == "LINK" or a.all:
            print(json.dumps(dict(a=x["id"], b=y["id"], verdict=v, **({} if f is None else
                  {k: f[k] for k in ("chi2", "dof", "prob", "r", "sigma_r", "a", "e", "i")}))))
    print(f"{n} pairs from different sectors tested", file=sys.stderr)
