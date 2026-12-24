"""Orbit cloud of the peak S3 1-3 fast (315.1, 432.0) and positions seen from ground sites.
Uses tools/c/link.py. Distances 4 to 40 au (geocentric), radial speed free, bound orbits only, both directions."""
import sys, json, numpy as np
sys.dont_write_bytecode = True
sys.path[:0] = ['/home/user/work/lead', '/home/user/tess-moving-objects/tools/c', '/home/user/work/fu_fast/code_c']
import link, ephem
from from_peak import Small, convert
from astropy.coordinates import EarthLocation
from astropy.time import Time
import astropy.units as u
from astropy.utils import iers
iers.conf.auto_download = False; iers.conf.auto_max_age = None
SITES = dict(decam=(-30.16606, -70.81489, 2215.), ztf=(33.3563, -116.8650, 1712.), cfht=(19.82525, -155.46888, 4204.), hsc=(19.8255, -155.4761, 4139.), ps1=(20.7071, -156.2559, 3048.), geo=None, skymapper=(-31.2734, 149.0644, 1165.))

def track():
    F = Small('/home/user/work/lead/data/small/s0003_1_3', 'fast')
    P = json.load(open('/home/user/work/lead/data/small/s0003_1_3/peaks_fast_fwd.json'))
    h = min((h for t in P.values() for h in t['hits']), key=lambda h: np.hypot(h['x'] - 315.1, h['y'] - 432.))
    t = convert(F, h); L = t['line']
    # star check (wcscheck.py): stars near the path sit at WCS + (0.21,0.24), (0.17,0.14), (0.15,-0.01) px on days 265, 277, 289. Take that out of the track.
    q = F.w.all_pix2world([[h['x'], h['y']], [h['x'] + 1, h['y']], [h['x'], h['y'] + 1]], 0); cd = np.cos(np.radians(q[0, 1])); J = (q[1:] - q[0]) * [cd, 1] * 3600
    off = -(0.177 * J[0] + 0.123 * J[1]); rt = 0.0025 * J[0] + 0.0104 * J[1]
    L['ra'] += off[0] / 3600 / cd; L['dec'] += off[1] / 3600; L['rate_ra'] += rt[0]; L['rate_dec'] += rt[1]; L['sigma_pos'] = 5.0; t['shift'] = (off.tolist(), rt.tolist())
    return t

def tdb(mjd): return Time(np.atleast_1d(np.asarray(mjd, float)), format='mjd', scale='utc').tdb.jd

def observer(mjd, site):
    """Barycentric ICRF position (AU) of a site. mjd is UTC."""
    o = ephem.earth(tdb(mjd))
    if SITES.get(site):
        la, lo, h = SITES[site]
        o = o + EarthLocation.from_geodetic(lo * u.deg, la * u.deg, h * u.m).get_gcrs_posvel(Time(np.atleast_1d(mjd), format='mjd', scale='utc'))[0].xyz.to_value(u.au).T
    return o

def cloud(t, n=4000, rlim=(4., 40.), chimax=9.5, seed=0, pos=None, rate=None):
    """Orbits whose line in the sector agrees with the track; chi2 (4 numbers) below chimax. Track errors drawn at random and weighted by chi2 after the fact is avoided: errors are drawn as Gaussians."""
    rng = np.random.default_rng(seed); D = link.Data([t]); A = np.stack([np.ones(len(D.t)), D.t - D.t0], 1); L = t['line']
    sp, sr = pos or L['sigma_pos'], rate or L['sigma_rate']; tt = D.t - D.t.mean(); Y0 = D.Y.copy(); P, el = [], []
    while len(P) < n:
        g = 1 / np.exp(rng.uniform(*np.log(rlim)))
        p = np.array([0, 0, 0, 0, g, rng.uniform(-1, 1) * np.sqrt(2 * link.GM * g) * g * 1.0])
        Y = Y0 + (rng.normal(0, sp, 2) + tt[:, None] * rng.normal(0, sr, 2)) / link.AS
        for _ in range(3):
            k = np.linalg.lstsq(A, Y - D.pred(p), rcond=None)[0]; p[:2] += k[0]; p[2:4] += k[1]
        e = link.elements(D, p)
        if e['e'] >= 1: continue
        P.append(p); el.append([1 / g, e['r'], e['a'], e['e'], e['i'], e['q']])
    return D, np.array(P), np.array(el)

def sky(D, P, mjd, site='geo'):
    """(orbits, times, 2) astrometric RA, Dec in degrees."""
    ts = tdb(mjd); ob = observer(mjd, site); s = np.argsort(ts); out = np.empty((len(P), len(ts), 2))
    for i, p in enumerate(P):
        v = link.model(p, D.F, D.o0, D.t0, ts, ob, link.PT[0], link.PP, link.MASS)
        out[i, :, 0] = np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360; out[i, :, 1] = np.degrees(np.arcsin(v[:, 2]))
    return out
