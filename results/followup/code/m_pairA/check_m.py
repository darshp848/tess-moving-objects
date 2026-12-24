"""Second orbit fit of the 14 DECam places of pair A, written by worker M without the helper's or session P's orbit code.
Integration: scipy DOP853, Sun and eight planets as moving points from DE440s; light time; observer = CTIO from astropy. Ground places only; TESS is not used."""
import json, re, sys, numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from jplephem.spk import SPK
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
K = SPK.open(sys.argv[1]); AU = 149597870.7; C = 173.144632674; G = 2.9591220828411951e-4
IM = {1: 6023600., 2: 408523.72, 3: 328900.56, 4: 3098703.59, 5: 1047.348644, 6: 3497.9018, 7: 22902.98, 8: 19412.26}
def body(n, t): return K[0, n].compute(t) / AU
txt = open('results/followup/m_pairA.md').read().split('## Images that passed')[1].split('## Images that did not pass')[0]
R = [(m[1], float(m[2]), float(m[3]), float(m[4])) for m in re.finditer(r'\| (c4d_\d+_\d+) \| ([\d.]+) \| ([\d.]+) \| (-[\d.]+) \|', txt)]; print(len(R), 'places')
t = Time([r[1] for r in R], format='jd', scale='utc'); T = t.tdb.jd; ra, de = np.radians([r[2] for r in R]), np.radians([r[3] for r in R])
site = EarthLocation.from_geodetic(-70.80653 * u.deg, -30.169661 * u.deg, 2241 * u.m); gp = site.get_gcrs(t).cartesian.xyz.to_value(u.au).T
E = np.array([(K[0, 3].compute(x) + K[3, 399].compute(x)) / AU for x in T]) + gp; T0 = 2458339.5
def acc(x, s):
    d = body(10, s) - x; a = G * d / np.linalg.norm(d) ** 3
    for n, m in IM.items(): d = body(n, s) - x; a = a + G / m * d / np.linalg.norm(d) ** 3
    return a
def orbit(s0):
    f = lambda s, y: np.r_[y[3:], acc(y[:3], s)]; o = [solve_ivp(f, (T0, e), s0, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True).sol for e in (T.min() - 1, T.max() + 1)]
    return lambda s: (o[0] if s < T0 else o[1])(s)[:3]
def res(s0):
    f = orbit(s0); out = []
    for i in range(len(T)):
        tau = .1
        for _ in range(4): d = f(T[i] - tau) - E[i]; tau = np.linalg.norm(d) / C
        d /= np.linalg.norm(d); out += [((np.arctan2(d[1], d[0]) - ra[i] + np.pi) % (2 * np.pi) - np.pi) * np.cos(de[i]) * 206264.806, (np.arcsin(d[2]) - de[i]) * 206264.806]
    return np.array(out)
ep = np.radians(84381.448 / 3600); Q = np.array([[1, 0, 0], [0, np.cos(ep), np.sin(ep)], [0, -np.sin(ep), np.cos(ep)]])
def elements(s0):
    v0 = (K[0, 10].compute(T0 + .5) - K[0, 10].compute(T0 - .5)) / AU; x, v = Q @ (s0[:3] - body(10, T0)), Q @ (s0[3:] - v0); r = np.linalg.norm(x); h = np.cross(x, v); e = np.cross(v, h) / G - x / r; a = 1 / (2 / r - v @ v / G); n = h / np.linalg.norm(h)
    return dict(a=a, e=np.linalg.norm(e), i=np.degrees(np.arccos(n[2])), node=np.degrees(np.arctan2(n[0], -n[1])) % 360, q=a * (1 - np.linalg.norm(e)), r=r)
# start: a plain circular-like guess at 18.4 au in the direction of the September 2018 place, NOT the helper's orbit
i = 7; d = np.array([np.cos(de[i]) * np.cos(ra[i]), np.cos(de[i]) * np.sin(ra[i]), np.sin(de[i])]); j = 5; w = np.array([np.cos(de[j]) * np.cos(ra[j]), np.cos(de[j]) * np.sin(ra[j]), np.sin(de[j])])
x = E[i] + 17.7 * d; x5 = E[j] + 18.1 * w; s0 = np.r_[x, (x - x5) / (T[i] - T[j])]; S = np.r_[np.full(3, .1), np.full(3, 1e-4)]
f = least_squares(lambda p: res(s0 + p * S), np.zeros(6), x_scale='jac', method='trf', max_nfev=60); s = s0 + f.x * S; r = f.fun.reshape(-1, 2); cov = np.linalg.inv(f.jac.T @ f.jac) * .1 ** 2
el = elements(s); sd = {k: float(np.std([elements(s + z * S)[k] for z in np.random.default_rng(1).multivariate_normal(np.zeros(6), cov, 300)])) for k in el}
print('elements from the Sun, JD', T0, {k: f'{el[k]:.4f} +- {sd[k]:.4f}' for k in el}); print('rms arcsec E, N', np.sqrt((r ** 2).mean(0)).round(3), 'largest', abs(r).max().round(3)); json.dump(dict(epoch_jd_tdb=T0, elements=el, sd=sd, residuals_arcsec={R[k][0]: r[k].round(3).tolist() for k in range(len(R))}), open('results/followup/m_pairA_check_m.json', 'w'), indent=1)
