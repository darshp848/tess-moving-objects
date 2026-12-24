"""Reviewer's own propagation and prediction for peak 3.
N-body: Sun + 8 planets (Earth-Moon as one mass at its barycentre), positions from JPL DE440s
(local file), test particle integrated with scipy DOP853. Astrometric topocentric ICRS place
with one light-time iteration loop (converged). No aberration or deflection (astrometric place,
which is what a tie to Gaia star positions measures)."""
import numpy as np, warnings
from scipy.integrate import solve_ivp
from astropy.time import Time
from astropy.coordinates import solar_system_ephemeris, get_body_barycentric, EarthLocation, get_body_barycentric_posvel
import astropy.units as u
warnings.filterwarnings('ignore')
EPH = '/home/user/tess-moving-objects/work/linkcache/de440s.bsp'
solar_system_ephemeris.set(EPH)
K2 = 0.01720209895 ** 2
# GM in units of solar GM (DE440 mass ratios Sun/planet)
BOD = {'sun': 1.0, 'mercury': 1 / 6023682.155592, 'venus': 1 / 408523.718658, 'earth-moon-barycenter': 1 / 328900.559708,
       'mars': 1 / 3098703.590291, 'jupiter': 1 / 1047.348625, 'saturn': 1 / 3497.901768, 'uranus': 1 / 22902.951, 'neptune': 1 / 19412.26}
C_AUD = 173.144632674
X0 = np.array([-36.983528, -12.236419, 16.188557, 0.000703653, -0.002369445, -0.001203161])
T0 = 2458941.25  # JD TDB

_grid = {}
def _tab(t0, t1, step=4.0):
    """tabulate planet positions on a grid and return cubic interpolators"""
    from scipy.interpolate import CubicSpline
    key = (round(t0), round(t1))
    if key in _grid: return _grid[key]
    ts = np.arange(min(t0, t1) - 3 * step, max(t0, t1) + 3 * step, step)
    T = Time(ts, format='jd', scale='tdb')
    sp = {b: CubicSpline(ts, get_body_barycentric(b, T).xyz.to_value(u.au).T) for b in BOD}
    _grid[key] = sp
    return sp

def propagate(x0, t0, ts):
    """state x0 at JD TDB t0 -> dense solution covering ts (array of JD TDB)"""
    ts = np.atleast_1d(ts); lo, hi = min(ts.min(), t0) - 2, max(ts.max(), t0) + 2
    sp = _tab(lo, hi)
    def f(t, y):
        a = np.zeros(3)
        for b, m in BOD.items():
            d = y[:3] - sp[b](t); a -= K2 * m * d / np.dot(d, d) ** 1.5
        return np.concatenate([y[3:], a])
    sols = []
    for end in (lo, hi):
        sols.append(solve_ivp(f, (t0, end), x0, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True))
    def pos(t):
        t = np.atleast_1d(t); out = np.empty((len(t), 3))
        m = t < t0
        if m.any(): out[m] = sols[0].sol(t[m])[:3].T
        if (~m).any(): out[~m] = sols[1].sol(t[~m])[:3].T
        return out
    return pos

CTIO = EarthLocation.of_site('ctio') if False else EarthLocation.from_geodetic(-70.80653 * u.deg, -30.16961 * u.deg, 2207 * u.m)  # Blanco 4 m (W84)

def obs_bary(utc_jd):
    """barycentric ICRS position (au) of the Blanco telescope at UTC JD(s)"""
    t = Time(np.atleast_1d(utc_jd), format='jd', scale='utc')
    e = get_body_barycentric('earth', t).xyz.to_value(u.au).T
    g, _ = CTIO.get_gcrs_posvel(t)
    return e + g.xyz.to_value(u.au).T, t.tdb.jd

def predict(utc_jd, x0=X0, t0=T0, pos=None, geocentric=False):
    """astrometric RA, Dec (deg, ICRS) and distance (au) at UTC JD(s)"""
    utc_jd = np.atleast_1d(np.asarray(utc_jd, float))
    o, tdb = obs_bary(utc_jd)
    if geocentric:
        o = get_body_barycentric('earth', Time(utc_jd, format='jd', scale='utc')).xyz.to_value(u.au).T
    if pos is None: pos = propagate(x0, t0, tdb)
    lt = np.zeros(len(tdb))
    for _ in range(4):
        d = pos(tdb - lt) - o; r = np.linalg.norm(d, axis=1); lt = r / C_AUD
    ra = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360; de = np.degrees(np.arcsin(d[:, 2] / r))
    return ra, de, r

if __name__ == '__main__':
    t = Time('2026-12-24T04:48:00', scale='utc').jd
    print('geocentric 2026-12-24.2:', predict(t, geocentric=True), 'expected 208.3740 +17.7582')
