"""One uniform orbit fit for all objects of the paper, from the published single-image positions only.

Barycentric state at JD 2460000.5 (TDB), test particle under the Sun, eight planets and Pluto (DE440s),
topocentric light-time correction, positions weighted with their stated errors. Reads psv/*.psv (ADES).
Writes orbits_fit.json, residuals.csv, loo.csv. Usage: orbits.py [object ...]
"""
import csv, glob, json, os, sys
from multiprocessing import Pool
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from astropy.time import Time
from astropy.coordinates import EarthLocation
from astropy import units as u
from astropy.utils import iers
from jplephem.spk import SPK

iers.conf.auto_download = False
HERE = os.path.dirname(os.path.abspath(__file__))
AU = 149597870.7; C = 299792.458 * 86400 / AU; T0 = 2460000.5
# GM in au^3/day^2 from the DE440 constants (km^3/s^2)
K = 86400.0 ** 2 / AU ** 3
GMKM = dict(sun=132712440041.27942, mercury=22031.868551, venus=324858.592, emb=398600.435507 + 4902.800118, mars=42828.375816,
            jupiter=126712764.1, saturn=37940584.8418, uranus=5794556.4, neptune=6836527.10058, pluto=975.5)
NAMES = list(GMKM); GM = np.array([GMKM[n] for n in NAMES]) * K; GMTOT = GM.sum()
IDS = dict(sun=10, mercury=1, venus=2, emb=3, mars=4, jupiter=5, saturn=6, uranus=7, neptune=8, pluto=9)
EPS = np.deg2rad(84381.448 / 3600); ROT = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]])  # equatorial -> ecliptic J2000

spk = SPK.open(os.path.join(HERE, 'eph', 'de440s.bsp'))
grid = np.arange(2451700.5, 2461500.5, 1.0)
SPL = CubicSpline(grid, np.stack([spk[0, IDS[n]].compute(grid).T / AU for n in NAMES], 1))   # (time, body, 3)
SUN = NAMES.index('sun')

CODES = {}
for l in open(os.path.join(HERE, 'eph', 'ObsCodes.html'), encoding='utf-8', errors='replace'):
    try: CODES[l[:3]] = (float(l[4:13]), float(l[13:21]), float(l[21:30]))
    except ValueError: pass


def observer(stn, t):
    """Barycentric place of the station (au, ICRF) at astropy time t."""
    lon, rc, rs = CODES[stn]; R = 6378.137
    loc = EarthLocation.from_geocentric(R * rc * np.cos(np.deg2rad(lon)), R * rc * np.sin(np.deg2rad(lon)), R * rs, unit=u.km)
    jd = t.tdb.jd
    earth = (spk[0, 3].compute(jd) + spk[3, 399].compute(jd)) / AU
    return earth + loc.get_gcrs_posvel(t)[0].xyz.to_value(u.au)


def deriv(t, y):
    d = SPL(t) - y[:3]; r2 = (d * d).sum(1)
    return np.concatenate([y[3:], (GM / r2 ** 1.5) @ d])


def propagate(y0, t0, times):
    """States at the given times (any order), from state y0 at t0."""
    out = np.empty((len(times), 6)); times = np.asarray(times, float)
    for side in (-1, 1):
        m = (times - t0) * side >= 0 if side == 1 else times < t0
        if not m.any(): continue
        end = times[m].max() if side == 1 else times[m].min()
        if end == t0: out[m] = y0; continue
        s = solve_ivp(deriv, (t0, end), y0, method='DOP853', rtol=1e-12, atol=1e-15, dense_output=True)
        out[m] = s.sol(times[m]).T
    return out


def deriv_many(t, y):
    Y = y.reshape(-1, 6); d = SPL(t)[None] - Y[:, None, :3]; r2 = (d * d).sum(2)
    return np.concatenate([Y[:, 3:], np.einsum('mb,mbk->mk', GM / r2 ** 1.5, d)], 1).ravel()


def predict_many(Y0, obs, t0=T0):
    """RA, Dec (rad), shape (m, n), for m starting states followed together."""
    Y0 = np.atleast_2d(Y0); m = len(Y0); T = obs['jd']; st = np.empty((m, len(T), 6))
    for past in (True, False):
        k = T < t0 if past else T >= t0
        if not k.any(): continue
        s = solve_ivp(deriv_many, (t0, T[k].min() if past else T[k].max()), Y0.ravel(), method='DOP853', rtol=1e-12, atol=1e-15, dense_output=True)
        st[:, k] = s.sol(T[k]).reshape(m, 6, -1).transpose(0, 2, 1)
    d = SPL(T)[None] - st[:, :, None, :3]; acc = np.einsum('mnb,mnbk->mnk', GM / (d * d).sum(3) ** 1.5, d)
    tau = np.linalg.norm(st[..., :3] - obs['pos'], axis=2) / C
    for _ in range(4):      # light time, second order from the state at the time of observation
        x = st[..., :3] - st[..., 3:] * tau[..., None] + 0.5 * acc * tau[..., None] ** 2
        v = x - obs['pos']; tau = np.linalg.norm(v, axis=2) / C
    v /= np.linalg.norm(v, axis=2)[..., None]
    return np.arctan2(v[..., 1], v[..., 0]), np.arcsin(v[..., 2])


def resid_many(Y0, obs):
    ra, de = predict_many(Y0, obs); dr = (obs['ra'] - ra + np.pi) % (2 * np.pi) - np.pi
    return np.stack([dr * np.cos(obs['dec']), obs['dec'] - de], 2) * 206264.806


def resid(y0, obs):
    """(dRA cos Dec, dDec) in arcsec, observed minus computed."""
    return resid_many(y0, obs)[0]


def slopes(y, obs, H):
    """d(residual)/d(scaled parameter), shape (2n, 6), arcsec."""
    D = np.concatenate([np.eye(6), -np.eye(6)]) * H * SCALE; r = resid_many(y + D, obs)
    return ((r[:6] - r[6:]) / (2 * H)).reshape(6, -1).T


def sub(obs, m): return {k: (v[m] if isinstance(v, np.ndarray) else [a for a, b in zip(v, m) if b]) for k, v in obs.items()}


def read(files):
    rows = []
    for f in files:
        for l in open(f, encoding='utf-8'):
            if l.startswith('permID'): H = l.rstrip('\n').split('|')
            elif l.startswith('|TMO'): rows.append(dict(zip(H, l.rstrip('\n').split('|'))) | {'file': os.path.basename(f)})
    rows.sort(key=lambda r: r['obsTime']); t = Time([r['obsTime'].rstrip('Z') for r in rows], scale='utc')
    return dict(jd=t.tdb.jd, ra=np.deg2rad([float(r['ra']) for r in rows]), dec=np.deg2rad([float(r['dec']) for r in rows]),
                err=np.array([[float(r['rmsRA']), float(r['rmsDec'])] for r in rows]), pos=np.array([observer(r['stn'], x) for r, x in zip(rows, t)]),
                rows=rows)


def kepler(M, e):
    E = M if e < 0.8 else np.pi
    for _ in range(100):
        s = (E - e * np.sin(E) - M) / (1 - e * np.cos(E)); E -= s
        if abs(s) < 1e-14: break
    return E


def state(a, e, i, om, w, M, mu):
    """Ecliptic elements (degrees) to an equatorial state."""
    i, om, w, M = np.deg2rad([i, om, w, M]); E = kepler((M + np.pi) % (2 * np.pi) - np.pi, e)
    r = a * (1 - e * np.cos(E)); n = np.sqrt(mu / a ** 3)
    x = np.array([a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E), 0]); v = np.array([-np.sin(E), np.sqrt(1 - e * e) * np.cos(E), 0]) * n * a * a / r
    co, so, cw, sw, ci, si = np.cos(om), np.sin(om), np.cos(w), np.sin(w), np.cos(i), np.sin(i)
    P = np.array([[co * cw - so * sw * ci, -co * sw - so * cw * ci, 0], [so * cw + co * sw * ci, -so * sw + co * cw * ci, 0], [sw * si, cw * si, 0]])
    return np.concatenate([ROT.T @ (P @ x), ROT.T @ (P @ v)])


def elements(y, mu):
    r, v = ROT @ y[:3], ROT @ y[3:]; R = np.linalg.norm(r); h = np.cross(r, v); n = np.array([-h[1], h[0], 0.0])
    ev = np.cross(v, h) / mu - r / R; e = np.linalg.norm(ev); a = 1 / (2 / R - v @ v / mu)
    i = np.arccos(h[2] / np.linalg.norm(h)); om = np.arctan2(n[1], n[0]); w = np.arctan2(np.cross(n, ev) @ h / np.linalg.norm(h), n @ ev)
    E = np.arctan2(r @ v / np.sqrt(mu * a), 1 - R / a); M = E - e * np.sin(E)
    return np.array([a, e, np.rad2deg(i), np.rad2deg(om) % 360, np.rad2deg(w) % 360, np.rad2deg(M) % 360, a * (1 - e)])


SCALE = np.array([1e-3] * 3 + [1e-6] * 3)


def fit(obs, y0):
    """Gauss-Newton with central differences; steps in position 1e-4 au, in velocity 1e-7 au/day."""
    w = 1 / obs['err']; y = np.array(y0, float); H = 0.1

    jac = lambda y: -slopes(y, obs, H) * w.ravel()[:, None]      # derivative of the prediction
    r = (resid(y, obs) * w).ravel(); chi2 = r @ r
    for _ in range(30):
        J = jac(y); N = np.linalg.norm(J, axis=0); step = np.linalg.lstsq(J / N, r, rcond=1e-14)[0] / N; f = 1.0
        while True:
            r2 = (resid(y + f * step * SCALE, obs) * w).ravel(); c2 = r2 @ r2
            if c2 <= chi2 + 1e-9 or f < 1e-3: break
            f /= 2
        gain = chi2 - c2
        if c2 <= chi2 + 1e-9: y = y + f * step * SCALE; r, chi2 = r2, c2
        if abs(gain) < 1e-7: break
    J = jac(y); N = np.linalg.norm(J, axis=0); cov = np.linalg.inv((J / N).T @ (J / N)) / np.outer(N, N)
    return y, cov, float(chi2)


def numjac(fun, y):
    c = []
    for k in range(6):
        h = np.zeros(6); h[k] = 1e-2; c.append((fun(y + h * SCALE) - fun(y - h * SCALE)) / 2e-2)
    return np.array(c).T


def night(r):       # local night: shift by the longitude of the station
    lon = CODES[r['stn']][0]; lon = lon - 360 if lon > 180 else lon
    return str((Time(r['obsTime'].rstrip('Z'), scale='utc') + lon / 360 * u.day - 0.5 * u.day).iso[:10]) + '/' + r['stn']


def one(arg):
    trk, c = arg; name = c['object']; out = {}; res = []; loo = []
    obs = read(sorted(glob.glob(os.path.join(HERE, 'psv', trk + '*.psv')))); n = len(obs['jd'])
    mu = GM[SUN]; ep = float(c['epoch_jd_tdb'])
    y = state(*[float(c[k]) for k in ('a_au', 'e', 'i_deg', 'node_deg', 'peri_deg', 'M_deg')], mu)
    s = SPL(ep)[SUN]; sv = SPL(ep, 1)[SUN]; y0 = propagate(y + np.concatenate([s, sv]), ep, [T0])[0]
    start = resid(y0, obs); y, cov, chi2 = fit(obs, y0); r = resid(y, obs)
    el = elements(y, GMTOT); J = numjac(lambda q: elements(q, GMTOT), y); sd = np.sqrt(np.diag(J @ cov @ J.T))
    hs = np.concatenate([SPL(T0)[SUN], SPL(T0, 1)[SUN]]); hel = elements(y - hs, GM[SUN])
    nights = [night(q) for q in obs['rows']]; un = sorted(set(nights))
    out[name] = dict(trkSub=trk, positions=n, nights=len(un), first=obs['rows'][0]['obsTime'], last=obs['rows'][-1]['obsTime'], arc_yr=float(np.ptp(obs['jd']) / 365.25),
                     stations=sorted({q['stn'] for q in obs['rows']}), epoch=T0, frame='barycentric, ecliptic J2000',
                     **{k: float(v) for k, v in zip(('a', 'e', 'i', 'node', 'peri', 'M', 'q'), el)}, sd={k: float(v) for k, v in zip(('a', 'e', 'i', 'node', 'peri', 'M', 'q'), sd)},
                     chi2=chi2, dof=2 * n - 6, rms_arcsec=float(np.sqrt((r ** 2).mean())), worst_sigma=float(abs(r / obs['err']).max()),
                     start_rms=float(np.sqrt((start ** 2).mean())), helio=dict(a=float(hel[0]), e=float(hel[1]), i=float(hel[2]), q=float(hel[6])),
                     r_helio_T0=float(np.linalg.norm(y[:3] - SPL(T0)[SUN])), state=y.tolist(), cov=(cov * np.outer(SCALE, SCALE)).tolist())
    for q, a, b, m in zip(obs['rows'], r, obs['err'], nights): res.append([name, q['obsTime'], q['stn'], q['band'], q['mag'], *a.round(4), *b, m, q['file']])
    for k in un:
        keep = np.array([m != k for m in nights]); o2 = sub(obs, keep); o1 = sub(obs, ~keep)
        y2, c2, _ = fit(o2, y); d = resid(y2, o1); P = slopes(y2, o1, 1e-2)
        pc = P @ c2 @ P.T; tot = pc + np.diag(o1['err'].ravel() ** 2); w = np.ones(len(o1['jd'])) / len(o1['jd']); A = np.kron(w, np.eye(2))
        md = A @ d.ravel(); mc = A @ tot @ A.T; x = float(md @ np.linalg.solve(mc, md)); s = np.sqrt(np.diag(mc))
        loo.append([name, k, int((~keep).sum()), *md.round(4), *s.round(4), round(float(np.hypot(*md)), 4), round(x, 3), int(abs(md[0]) < 2 * s[0] and abs(md[1]) < 2 * s[1])])
    o = out[name]; print(f"{name:4s} n {n:2d} nights {len(un):2d} a {o['a']:.4f}({o['sd']['a']:.4f}) e {o['e']:.5f} i {o['i']:.4f} q {o['q']:.3f} chi2 {chi2:.1f}/{o['dof']} rms {o['rms_arcsec']:.3f} worst {o['worst_sigma']:.2f} | helio a {o['helio']['a']:.3f} | start rms {o['start_rms']:.3f}", flush=True)
    return out, res, loo


def main():
    cat = {r['trkSub']: r for r in csv.DictReader(open(os.path.join(HERE, 'catalog.csv'), encoding='utf-8'))}
    cat['TMO0003'] = dict(object='A1', a_au=45.6869, e=0.16362, i_deg=27.87784, node_deg=98.6450, peri_deg=159.580, M_deg=-53.757, epoch_jd_tdb=2458941.25)   # results/followup/peak3_final.md
    want = sys.argv[1:]; todo = [kv for kv in sorted(cat.items(), key=lambda kv: int(kv[1]['object'][1:])) if not want or kv[1]['object'] in want]
    out = {}; res = []; loo = []
    with Pool(4) as p:
        for o, r, l in p.map(one, todo, chunksize=1): out |= o; res += r; loo += l
    json.dump(out, open(os.path.join(HERE, 'orbits_fit.json'), 'w'), indent=1)
    for fn, head, rows in (('residuals.csv', 'object,time,stn,band,mag,dra,ddec,era,edec,night,file', res), ('loo.csv', 'object,night,n,dra,ddec,sra,sdec,dist,chi2_2d,within2sigma', loo)):
        with open(os.path.join(HERE, fn), 'w', newline='') as h: h.write(head + '\n'); csv.writer(h).writerows(rows)
    L = np.array([[float(x[7]), float(x[8]), x[9]] for x in loo]); print('nights left out', len(L), 'within 2 sigma', int(L[:, 2].sum()), 'median distance', np.median(L[:, 0]))


if __name__ == '__main__': main()
