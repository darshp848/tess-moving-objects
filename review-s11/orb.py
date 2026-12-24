"""Own orbit code for the S11 review: N-body (Sun + giant planets), observer TESS or Earth centre, light time."""
import numpy as np, json
from scipy.interpolate import CubicHermiteSpline
D = '/home/user/s11data/'
GMS = 2.959122082855911e-4 + 1.7687e-9   # Sun + inner planets, au^3/d^2
GMP = dict(jup=2.825345909524226e-7, sat=8.459715185680659e-8, ura=1.292024916781969e-8, nep=1.524358900784276e-8)
GMT = GMS + sum(GMP.values())
C = 173.1446326846693  # au/day
KMS = 1731.456836805   # km/s per au/day
_pl = np.load(D + 'planets.npz')
SPL = {k: CubicHermiteSpline(_pl[k][:, 0] - 2457000., _pl[k][:, 1:4], _pl[k][:, 4:7]) for k in _pl.files}
EPS = np.radians(23.4392911)
def earth(t): return SPL['earth'](t)
def earth_v(t): return SPL['earth'](t, 1)
class Obs:
    """observer positions: Earth centre plus optional geocentric offset table (t, x, y, z)."""
    def __init__(self, geo=None): self.geo = geo
    def __call__(self, t):
        t = np.atleast_1d(t); p = earth(t)
        if self.geo is not None:
            g = self.geo; ok = (t >= g[0, 0]) & (t <= g[-1, 0])
            for i in range(3): p[:, i] += np.where(ok, np.interp(t, g[:, 0], g[:, i + 1]), 0)
        return p
def accel(r, pp):
    a = np.zeros_like(r)
    for gm, p in pp:
        d = r - p; a -= gm * d / (np.sum(d * d, axis=-1, keepdims=True) ** 1.5)
    return a
class Prop:
    """integrate N states from t0 on a fixed grid of step h covering [tmin, tmax]; Hermite interpolation."""
    def __init__(self, t0, tmin, tmax, h=4.0):
        self.t0 = t0; self.h = h
        self.nf = max(int(np.ceil((tmax - t0) / h)), 0) + 1; self.nb = max(int(np.ceil((t0 - tmin) / h)), 0) + 1
        def table(sign, n):
            ts = t0 + sign * h * np.arange(0, n + 0.25, 0.5)
            return [[(GMS, SPL['sun'](tt))] + [(GMP[k], SPL[k](tt)) for k in GMP] for tt in ts]
        self.tf = table(+1, self.nf); self.tb = table(-1, self.nb)
    def run(self, s0):
        s0 = np.atleast_2d(s0); N = len(s0)
        def go(sign, n, tab):
            h = sign * self.h; r = s0[:, :3].copy(); v = s0[:, 3:].copy(); R = [r.copy()]; V = [v.copy()]
            for k in range(n):
                p0, p1, p2 = tab[2 * k], tab[2 * k + 1], tab[2 * k + 2]
                k1r = v; k1v = accel(r, p0)
                k2r = v + 0.5 * h * k1v; k2v = accel(r + 0.5 * h * k1r, p1)
                k3r = v + 0.5 * h * k2v; k3v = accel(r + 0.5 * h * k2r, p1)
                k4r = v + h * k3v; k4v = accel(r + h * k3r, p2)
                r = r + h / 6 * (k1r + 2 * k2r + 2 * k3r + k4r); v = v + h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
                R.append(r.copy()); V.append(v.copy())
            return np.array(R), np.array(V)
        Rf, Vf = go(+1, self.nf, self.tf); Rb, Vb = go(-1, self.nb, self.tb)
        self.T = np.concatenate([self.t0 - self.h * np.arange(self.nb, 0, -1), self.t0 + self.h * np.arange(0, self.nf + 1)])
        self.R = np.concatenate([Rb[:0:-1], Rf]); self.V = np.concatenate([Vb[:0:-1], Vf])
        return self
    def pos(self, t):
        """positions at times t (array M) -> (M, N, 3); also velocity."""
        t = np.atleast_1d(t); k = np.clip(np.floor((t - self.T[0]) / self.h).astype(int), 0, len(self.T) - 2)
        s = ((t - self.T[k]) / self.h)[:, None, None]; h = self.h
        r0, r1, v0, v1 = self.R[k], self.R[k + 1], self.V[k], self.V[k + 1]
        h00 = 2 * s ** 3 - 3 * s ** 2 + 1; h10 = s ** 3 - 2 * s ** 2 + s; h01 = -2 * s ** 3 + 3 * s ** 2; h11 = s ** 3 - s ** 2
        return h00 * r0 + h10 * h * v0 + h01 * r1 + h11 * h * v1
    def observe(self, t, obs_pos):
        """t (M), obs_pos (M,3) -> ra, dec (deg) arrays (M, N), delta (M, N), r_helio (M, N)."""
        p = self.pos(t); d = p - obs_pos[:, None, :]; dist = np.linalg.norm(d, axis=-1)
        for _ in range(2):
            N = p.shape[1]
            p = np.stack([self.pos(t - dist[:, j] / C)[:, j] for j in range(N)], axis=1) if N <= 4 else self._lt(t, dist)
            d = p - obs_pos[:, None, :]; dist = np.linalg.norm(d, axis=-1)
        ra = np.degrees(np.arctan2(d[..., 1], d[..., 0])) % 360; dec = np.degrees(np.arcsin(d[..., 2] / dist))
        rh = np.linalg.norm(p - SPL['sun'](t)[:, None, :], axis=-1)
        return ra, dec, dist, rh
    def _lt(self, t, dist):
        # light-time shifted positions for many orbits: first-order using velocity
        p = self.pos(t); eps = 1e-3
        v = (self.pos(t + eps) - self.pos(t - eps)) / (2 * eps)
        return p - v * (dist / C)[..., None]
def state_from(par, t0, obs0):
    """par (N,6): ra, dec (deg), mu_ra* , mu_dec (deg/day), delta (au), deltadot (au/day) -> barycentric states at t0."""
    par = np.atleast_2d(par); a = np.radians(par[:, 0]); d = np.radians(par[:, 1])
    n = np.c_[np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]; e = np.c_[-np.sin(a), np.cos(a), 0 * a]; nn = np.c_[-np.sin(d) * np.cos(a), -np.sin(d) * np.sin(a), np.cos(d)]
    r = obs0[None, :] + par[:, 4:5] * n
    v = earth_v(np.array([t0]))[0][None, :] + par[:, 5:6] * n + par[:, 4:5] * (np.radians(par[:, 2:3]) * e + np.radians(par[:, 3:4]) * nn)
    return np.c_[r, v]
def elements(s, t0, helio=True):
    """osculating elements from barycentric states (N,6): returns dict of arrays: inv_a, e, q, i (ecliptic, deg), node, peri, r, rdot(km/s)."""
    s = np.atleast_2d(s)
    if helio:
        r = s[:, :3] - SPL['sun'](np.array([t0]))[0]; v = s[:, 3:] - SPL['sun'](np.array([t0]), 1)[0]; mu = GMS
    else:
        r = s[:, :3]; v = s[:, 3:]; mu = GMT
    ce, se = np.cos(EPS), np.sin(EPS)
    rot = lambda x: np.c_[x[:, 0], ce * x[:, 1] + se * x[:, 2], -se * x[:, 1] + ce * x[:, 2]]
    r = rot(r); v = rot(v)
    rn = np.linalg.norm(r, axis=1); v2 = np.sum(v * v, axis=1)
    inv_a = 2 / rn - v2 / mu
    hvec = np.cross(r, v); hn = np.linalg.norm(hvec, axis=1)
    evec = np.cross(v, hvec) / mu - r / rn[:, None]; e = np.linalg.norm(evec, axis=1)
    q = hn ** 2 / mu / (1 + e)
    inc = np.degrees(np.arccos(hvec[:, 2] / hn))
    node = np.degrees(np.arctan2(hvec[:, 0], -hvec[:, 1])) % 360
    nvec = np.c_[-hvec[:, 1], hvec[:, 0], 0 * hn]; nn = np.linalg.norm(nvec, axis=1)
    peri = np.degrees(np.arccos(np.clip(np.sum(nvec * evec, axis=1) / (nn * e), -1, 1))); peri = np.where(evec[:, 2] < 0, 360 - peri, peri)
    rdot = np.sum(r * v, axis=1) / rn
    # time of perihelion (approx, two-body): true anomaly and universal-free estimate for near-parabolic
    cosf = np.clip(np.sum(evec * r, axis=1) / (e * rn), -1, 1); f = np.arccos(cosf) * np.sign(rdot)
    return dict(inv_a=inv_a, e=e, q=q, i=inc, node=node, peri=peri, r=rn, rdot=rdot * KMS, f=np.degrees(f))
def load_normal(sec):
    pts = [p for p in json.load(open(f'normal_s{sec}.json')) if p['used']]
    geo = np.load(D + f'tess_geo_s{sec}.npy')
    t = np.array([p['t_sc'] for p in pts]); o = Obs(geo)(t)
    return dict(t=t, obs=o, ra=np.array([p['ra'] for p in pts]), dec=np.array([p['dec'] for p in pts]), Jinv=np.array([np.linalg.inv(np.array(p['J'])) for p in pts]),
                err=np.array([[p['ex'], p['ey']] for p in pts]), geo=geo)
def resid(prop, data):
    """residuals in px / error for all orbits: (M, N, 2)."""
    ra, dec, dist, rh = prop.observe(data['t'], data['obs'])
    ds = np.stack([((ra - data['ra'][:, None] + 180) % 360 - 180) * np.cos(np.radians(data['dec']))[:, None] * 3600, (dec - data['dec'][:, None]) * 3600], axis=-1)  # arcsec
    px = np.einsum('mij,mnj->mni', data['Jinv'], ds)
    return px / data['err'][:, None, :], dist, rh
