"""Session G: own orbit fit and prediction, separate from search/orbit.py and code_e.
N-body: Sun and 8 planet systems from DE440s (point masses, Newtonian), DOP853. Observer: CTIO through astropy (ITRS -> GCRS), or TESS
(JPL Horizons vectors cached by search/known.tess: ephemeris data only). Light time iterated. Positions are astrometric ICRF.
obs: list of dict(mjd_utc_mid, ra, dec, sig_arcsec, site 'ctio' | 'tess', name). TESS times are BTJD (TDB at the barycentre) and are turned
into spacecraft TDB with the direction of the source."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects')
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from jplephem.spk import SPK
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
K = SPK.open('/home/user/tess-moving-objects/work/linkcache/de440s.bsp'); AU = 149597870.7; CL = 173.144632674   # au/day
GM = np.array([1.32712440041279419e11, 2.2031868551e4, 3.24858592e5, 4.03503235625e5, 4.2828375816e4, 1.26712764100e8, 3.7940584841800e7, 5.794556400e6, 6.836527100580e6]) / AU**3 * 86400**2  # Sun, Mercury .. Neptune systems (Earth = Earth + Moon)
BOD = (10, 1, 2, 3, 4, 5, 6, 7, 8); CTIO = EarthLocation.from_geodetic(-70.81489 * u.deg, -30.16606 * u.deg, 2215 * u.m)


def bodies(t): return np.array([K[0, b].compute(t) for b in BOD]) / AU


def rhs(t, y):
    d = y[:3] - bodies(t); return np.r_[y[3:], -(GM[:, None] * d / (np.linalg.norm(d, axis=1)**3)[:, None]).sum(0)]


def tdb_of_utc(mjd): return Time(mjd, format='mjd', scale='utc').tdb.jd


def earth(t): return (K[0, 3].compute(t) + K[3, 399].compute(t)) / AU


def ctio(mjd_utc):
    """Barycentric position (au) of CTIO at a UTC MJD."""
    T = Time(mjd_utc, format='mjd', scale='utc'); p, v = CTIO.get_gcrs_posvel(T); return earth(T.tdb.jd) + p.xyz.to_value(u.au)


_tess = {}
def tess(sector, btjd):
    from search import known
    if sector not in _tess: _tess[sector] = known.tess(sector)
    return np.asarray(_tess[sector](btjd), float).reshape(3)


class Fit:
    def __init__(self, obs, t0):
        self.obs = obs; self.t0 = t0; self.prior = True; self.T = []; self.O = []
        for o in obs:
            if o['site'] == 'ctio': t = float(tdb_of_utc(o['mjd'])); self.T.append(t); self.O.append(ctio(o['mjd']))
            else:
                uv = unit(o['ra'], o['dec']); b = o['btjd']; O = tess(o['sector'], b)
                for _ in range(3): ts = b - O @ uv / CL; O = tess(o['sector'], ts)    # BTJD -> TDB at the spacecraft
                self.T.append(ts + 2457000.); self.O.append(O)
        self.T = np.array(self.T); self.O = np.array(self.O); self.U = np.array([unit(o['ra'], o['dec']) for o in obs]); self.sig = np.array([o['sig'] for o in obs])

    def sky(self, y0, T=None, O=None):
        """Unit vectors seen from O at T for the state y0 at t0."""
        T = self.T if T is None else np.atleast_1d(T); O = self.O if O is None else np.atleast_2d(O); lo, hi = min(T.min(), self.t0) - 2, max(T.max(), self.t0) + 2; sols = []
        if lo < self.t0: sols.append(solve_ivp(rhs, (self.t0, lo), y0, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True))
        if hi > self.t0: sols.append(solve_ivp(rhs, (self.t0, hi), y0, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True))
        def pos(t):
            for s in sols:
                a, b = sorted((s.t[0], s.t[-1]))
                if a <= t <= b: return s.sol(t)[:3]
        out = []
        for t, o in zip(T, O):
            lt = 0.
            for _ in range(3): d = pos(t - lt) - o; lt = np.linalg.norm(d) / CL
            out.append(d / np.linalg.norm(d))
        return np.array(out)

    def resid(self, y0):
        """(n, 2) residuals East, North in arcsec (computed minus observed)."""
        S = self.sky(y0); R = []
        for s, uo in zip(S, self.U):
            e = np.cross([0, 0, 1.], uo); e /= np.linalg.norm(e); n = np.cross(uo, e); R.append((s @ e / (s @ uo), s @ n / (s @ uo)))
        return np.array(R) * 206264.806

    def fit(self, y0):
        sc = np.r_[np.full(3, 1e-4), np.full(3, 1e-7)]
        def pri(y):
            # prior for short arcs, as in the rule ("one bound orbit"): radial speed 0 +- 2 escape speeds / 1 ... weak; wall at 0.97 of the escape energy
            s = K[0, 10].compute_and_differentiate(self.t0); x = y[:3] - s[0] / AU; v = y[3:] - s[1] / AU; rr = np.linalg.norm(x); ve = np.sqrt(2 * GM[0] / rr); return [30 * max(v @ v / ve**2 - .97, 0), .5 * (v @ x / rr) / ve]
        f = lambda p: np.r_[(self.resid(y0 + p * sc) / self.sig[:, None]).ravel(), pri(y0 + p * sc) if self.prior else []]; r = least_squares(f, np.zeros(6), x_scale=1., diff_step=1e-3, method='lm', max_nfev=400)
        y = y0 + r.x * sc; J = r.jac / sc[None]; C = np.linalg.pinv(J.T @ J); return y, float(2 * r.cost), C


def unit(ra, de): a, d = np.radians(ra), np.radians(de); return np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])


def radec(v): return float(np.degrees(np.arctan2(v[1], v[0])) % 360), float(np.degrees(np.arcsin(v[2] / np.linalg.norm(v))))


def elements(y, t):
    """Heliocentric ecliptic J2000 a, e, i, q, r from a barycentric ICRF state."""
    s = K[0, 10].compute_and_differentiate(t); x = y[:3] - s[0] / AU; v = y[3:] - s[1] / AU; r = np.linalg.norm(x); mu = GM[0]; a = 1 / (2 / r - v @ v / mu); h = np.cross(x, v); ev = np.cross(v, h) / mu - x / r; e = np.linalg.norm(ev)
    ob = np.radians(23.4392911); hz = -np.sin(ob) * h[1] + np.cos(ob) * h[2]; return dict(a=float(a), e=float(e), i=float(np.degrees(np.arccos(hz / np.linalg.norm(h)))), q=float(a * (1 - e)), r=float(r))


def predict(F, y, C, mjds, n=200, seed=0):
    """Place at CTIO at each UTC MJD for the best orbit and n draws: list of (ra, dec, cov arcsec^2 E N)."""
    rng = np.random.default_rng(seed); Y = np.r_[y[None], rng.multivariate_normal(y, C, n)]; T = np.array([float(tdb_of_utc(m)) for m in mjds]); O = np.array([ctio(m) for m in mjds]); S = np.array([F.sky(q, T, O) for q in Y]); out = []
    for k in range(len(mjds)):
        ra0, de0 = radec(S[0, k]); uo = S[0, k]; e = np.cross([0, 0, 1.], uo); e /= np.linalg.norm(e); nn = np.cross(uo, e); X = np.array([S[1:, k] @ e, S[1:, k] @ nn]) * 206264.806; out.append((ra0, de0, np.cov(X)))
    return out
