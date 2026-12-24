"""Sectors 100 and 101 for the Sector 11 object: where does the orbit through Sectors 11 and 37 and the DECam source of 23 May 2018 go?
Refit in full (6 numbers, 15 TESS places + 1 DECam place), linear covariance, 1500 samples. Reads no pixels of the two sectors."""
import json, sys, numpy as np
from search import orbit, known, load
C = known.CLIGHT; T0 = 2458610.0
J = json.load(open('results/followup/s11peak_orbit.json')); P = J['tess_positions']; D = J['decam_2018_05_23']
from search.followup import SITE
from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
obs = []
for p in P:
    O = known.tess(p['sector']); n = known.sky2unit(p['ra'], p['dec']).ravel(); t = p['btjd'] - O(p['btjd']) @ n / C
    obs.append((t + 2457000, O(t), p['ra'], p['dec'], p['ex'] * 21, p['ey'] * 21))
t = Time(D['mjd'], format='mjd', scale='utc'); s = SITE['decam']; e = (known.eph()[0, 3].compute(t.tdb.jd) + known.eph()[3, 399].compute(t.tdb.jd)) / known.AU + EarthLocation.from_geodetic(s[0]*u.deg, s[1]*u.deg, s[2]*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
obs.append((t.tdb.jd, e, *D['mean'], .3, .3))
t2 = Time(58529.3215, format='mjd', scale='utc'); e2 = (known.eph()[0, 3].compute(t2.tdb.jd) + known.eph()[3, 399].compute(t2.tdb.jd)) / known.AU + EarthLocation.from_geodetic(s[0]*u.deg, s[1]*u.deg, s[2]*u.m).get_gcrs_posvel(t2)[0].xyz.to_value(u.au)
obs.append((t2.tdb.jd, e2, 217.13133, -30.47911, .4, .4))     # faint g source of 15 February 2019, used only for rule 2
S0 = np.array(J['barycentric_icrf_state_au_auday'])
def resid(B, use):
    O = orbit.Orbits(B, np.full(len(B), J['epoch_jd_tdb']), 2458240, 2459400, h=4.); out = []
    for jd, ob, ra, de, ea, ed in [obs[k] for k in use]:
        a, d = known.unit2sky(O.seen(jd, ob)[0]); out += [((a - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600 / ea, (d - de) * 3600 / ed]
    return np.array(out).T
def fit(use):
    x = S0.copy(); st = np.r_[np.full(3, 1e-4), np.full(3, 1e-7)]
    for _ in range(5):
        R = resid(np.vstack([x, x + np.diag(st), x - np.diag(st)]), use); A = ((R[1:7] - R[7:]) / 2).T; dx = np.linalg.lstsq(A, -R[0], rcond=1e-14)[0]; x = x + dx * st
    R = resid(np.vstack([x, x]), use)[0]; cov = np.linalg.inv(A.T @ A) * np.outer(st, st); return x, cov, float(R @ R)
def where(x, cov, sec, cam, ccd, seed=1, n=1500):
    X = np.vstack([x, np.random.default_rng(seed).multivariate_normal(x, cov, n - 1)]); H = orbit.headers(sec, (cam,), (ccd,)); return X
if __name__ == '__main__':
    out = {}
    for name, use in (('TESS and DECam', range(16)), ('TESS only', range(15)), ('TESS, May 2018 and February 2019', range(17))):
        R0 = resid(np.vstack([S0, S0]), list(use))[0]; print('chi2 at the earlier orbit', round(float(R0 @ R0), 1)); x, cov, c2 = fit(list(use)); X = np.vstack([x, np.random.default_rng(1).multivariate_normal(x, cov, 1499)]); O = orbit.Orbits(X, np.full(1500, J['epoch_jd_tdb']), 2458200, 2461200, h=8.)
        h = known.sun_state(J['epoch_jd_tdb']); el = orbit.elements(X[:, :3] - h[0][0], X[:, 3:] - h[1][0]); print(name, 'chi2', round(c2, 1), 'for', 2 * len(use) - 6, {k: (round(float(v[0]), 4), round(float(v.std()), 4)) for k, v in el.items() if k != 'a'})
        out[name] = dict(state=x.tolist(), cov=cov.tolist(), chi2=c2)
        for sec, tm in ((11, 1610.), (37, 2322.), (100, None), (101, None)):
            ob = known.tess(sec); tm = tm or known.mids()[sec] - 2457000; U, d, r = O.seen(tm + 2457000, ob(tm)); a, b = known.unit2sky(U); da = ((a - a[0] + 180) % 360 - 180) * np.cos(np.radians(b[0])) * 3600; db = (b - b[0]) * 3600
            print('  S', sec, round(tm, 1), 'RA', round(float(a[0]), 5), 'Dec', round(float(b[0]), 5), 'dist', round(float(d[0]), 2), 'r', round(float(r[0]), 2), 'spread arcsec 1 sigma', np.round([da.std(), db.std()], 1))
    json.dump(out, open('results/followup/s11_third_orbit.json', 'w'))
