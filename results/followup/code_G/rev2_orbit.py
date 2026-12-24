"""Reviewer 2: own n-body orbit fit of the S28 1-3 object. Sun + 8 planet systems + Pluto from de440s.bsp (jplephem), barycentric ICRF.
Does not import any other orbit code of this repository. Usage: rev2_orbit.py OBS.json FIT.json out.json"""
import sys, json, numpy as np
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import EarthLocation
from astropy.utils import iers
import astropy.units as u
iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'warn'
K = SPK.open('/home/user/tess-moving-objects/work/linkcache/de440s.bsp')
AU = 149597870.7; C = 299792.458 * 86400 / AU
GM = {10: 2.9591220828411956e-4, 1: 4.9125001948893e-11, 2: 7.2434523326441e-10, 3: 8.9970113929473e-10, 4: 9.5495488297258e-11,
      5: 2.8253458252257e-7, 6: 8.4597059933762e-8, 7: 1.2920265649682e-8, 8: 1.5243573478851e-8, 9: 2.1750964648933e-12}
def bpos(b, jd): return K[0, b].compute(jd) / AU
def rhs(t, s):
    jd = t + 2400000.5; a = np.zeros(3)
    for b, g in GM.items():
        d = s[:3] - bpos(b, jd); a -= g * d / np.linalg.norm(d)**3
    return np.r_[s[3:], a]
SITE = {'c4d': EarthLocation.from_geodetic(-70.81489 * u.deg, -30.16606 * u.deg, 2215 * u.m), 'F51': EarthLocation.from_geodetic(-156.2559 * u.deg, 20.7071 * u.deg, 3052 * u.m)}
def site(name): return SITE['c4d'] if name.startswith('c4d') else SITE['F51']
def prep(obs):
    """per row: TDB MJD, observer barycentric position (au)."""
    o = []
    for mjd, ra, de, sg, nm in obs:
        t = Time(mjd, format='mjd', scale='utc'); tdb = t.tdb.mjd; jd = tdb + 2400000.5
        e = (K[0, 3].compute(jd) + K[3, 399].compute(jd)) / AU
        g = site(nm).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
        o.append((tdb, e + g))
    return o
def predict(state, t0, P):
    ts = np.array([p[0] for p in P]); out = np.zeros((len(P), 2)); 
    sols = {}
    for sgn in (-1, 1):
        m = (ts - t0) * sgn > 0
        if m.any():
            end = ts[m].min() - 1 if sgn < 0 else ts[m].max() + 1
            sols[sgn] = solve_ivp(rhs, (t0, end), state, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True)
    for k, (t, ob) in enumerate(P):
        f = sols[1 if t > t0 else -1].sol; lt = 0
        for _ in range(3):
            d = f(t - lt)[:3] - ob; lt = np.linalg.norm(d) / C
        out[k] = np.degrees(np.arctan2(d[1], d[0])) % 360, np.degrees(np.arcsin(d[2] / np.linalg.norm(d)))
    return out
def resid(state, t0, obs, P, w=True):
    p = predict(state, t0, P); r = []
    for (mjd, ra, de, sg, nm), (a, d) in zip(obs, p):
        x = ((ra - a + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600; y = (de - d) * 3600; r += [x / sg, y / sg] if w else [x, y]
    return np.array(r)
def fit(obs, s0, t0):
    P = prep(obs); sc = np.array([1e-3] * 3 + [1e-6] * 3)
    r = least_squares(lambda q: resid(s0 + q * sc, t0, obs, P), np.zeros(6), x_scale=1, diff_step=1e-4 * np.ones(6), xtol=1e-14, ftol=1e-14, gtol=1e-14)
    return s0 + r.x * sc, r
def elements(state, t0):
    jd = t0 + 2400000.5; p, v = K[0, 10].compute_and_differentiate(jd); r = state[:3] - p / AU; w = state[3:] - v / AU
    e_ = np.radians(23.4392911111); R = np.array([[1, 0, 0], [0, np.cos(e_), np.sin(e_)], [0, -np.sin(e_), np.cos(e_)]]); r = R @ r; w = R @ w; mu = GM[10]
    h = np.cross(r, w); n = np.cross([0, 0, 1], h); rn = np.linalg.norm(r); ev = np.cross(w, h) / mu - r / rn; e = np.linalg.norm(ev); a = 1 / (2 / rn - w @ w / mu)
    i = np.degrees(np.arccos(h[2] / np.linalg.norm(h))); node = np.degrees(np.arctan2(n[1], n[0])) % 360
    peri = np.degrees(np.arccos(n @ ev / np.linalg.norm(n) / e)); peri = 360 - peri if ev[2] < 0 else peri
    nu = np.arccos(np.clip(ev @ r / e / rn, -1, 1)); nu = -nu if r @ w < 0 else nu
    E = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(nu / 2)); M = np.degrees(E - e * np.sin(E)); nmo = np.sqrt(mu / a**3)
    return dict(a=a, e=e, i=i, node=node, peri=peri, M=M, r=rn, q=a * (1 - e), Tperi_mjd_tdb=t0 - np.radians(M) / nmo)
def night(nm):
    if 'F51' in nm: return '2019-09-19 F51'
    return '20' + nm[4:6] + '-' + nm[6:8] + '-' + nm[8:10]
if __name__ == '__main__':
    obs = json.load(open(sys.argv[1])); F = json.load(open(sys.argv[2])); s0 = np.array(F['state']); t0 = F['epoch_mjd_tdb']; out = {}
    P = prep(obs); r0 = resid(s0, t0, obs, P, False)
    print('session state through my integrator: rms %.3f max %.3f arcsec' % (np.sqrt((r0**2).mean()), abs(r0).max())); out['session_state_my_model'] = dict(rms=float(np.sqrt((r0**2).mean())), max=float(abs(r0).max()))
    # start well away from the session's state
    rng = np.random.default_rng(1); s1 = s0 + np.r_[rng.normal(0, 3e-3, 3), rng.normal(0, 3e-6, 3)]
    s, r = fit(obs, s1, t0); rr = resid(s, t0, obs, P, False); el = elements(s, t0)
    print('ALL 8: chi2 %.3f rms %.3f max %.3f arcsec' % ((resid(s, t0, obs, P)**2).sum(), np.sqrt((rr**2).mean()), abs(rr).max())); print(' resid', np.round(rr.reshape(-1, 2), 3).tolist()); print(' elements', {k: round(v, 5) for k, v in el.items()}); print(' state diff from session', s - s0)
    out['all'] = dict(state=s.tolist(), chi2=float((resid(s, t0, obs, P)**2).sum()), rms=float(np.sqrt((rr**2).mean())), max=float(abs(rr).max()), resid=rr.reshape(-1, 2).tolist(), elements=el)
    nights = sorted(set(night(o[4]) for o in obs))
    def test(keep, label):
        A = [o for o in obs if night(o[4]) in keep]; B = [o for o in obs if night(o[4]) not in keep]
        sa, ra_ = fit(A, s1, t0); ra2 = resid(sa, t0, A, prep(A), False); rb = resid(sa, t0, B, prep(B), False).reshape(-1, 2); miss = {}
        for o, x in zip(B, rb): miss.setdefault(night(o[4]), []).append(float(np.hypot(*x)))
        ela = elements(sa, t0)
        print(label, 'fit rms %.3f (%d positions)' % (np.sqrt((ra2**2).mean()), len(A)), 'miss arcsec', {k: [round(v, 2) for v in vv] for k, vv in miss.items()}, 'dE,dN', np.round(rb, 2).tolist(), 'a %.1f e %.4f i %.3f q %.3f' % (ela['a'], ela['e'], ela['i'], ela['q']), flush=True)
        out[label] = dict(state=sa.tolist(), fit_rms=float(np.sqrt((ra2**2).mean())), miss=miss, d=rb.tolist(), elements=ela)
    for n in nights: test([m for m in nights if m != n], 'leave out ' + n)
    passed = ['2019-09-19 F51', '2021-11-18', '2022-10-29']
    test(passed, 'fit rule-passing nights only'); test([m for m in nights if m not in passed], 'fit after-the-fact nights only')
    json.dump(out, open(sys.argv[3], 'w'), indent=1)
