"""Orbits from the TESS track points alone (TESS position from JPL Horizons, body -95), my own n-body code.
(1) each sector alone, (2) both sectors as one body. Used only to ask CADC SSOIS for images and to test the link."""
import sys, os, json, numpy as np, requests
from astropy.time import Time
from astropy.coordinates import get_body_barycentric_posvel
import astropy.units as u
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import orbit, track
UA = {'User-Agent': 'astro-research-client/1.0'}
def tess_pos(jd_tdb):
    q = {'format': 'json', 'COMMAND': "'-95'", 'CENTER': "'500@0'", 'EPHEM_TYPE': "'VECTORS'", 'REF_PLANE': "'FRAME'", 'OUT_UNITS': "'AU-D'", 'VEC_TABLE': "'2'", 'CSV_FORMAT': "'YES'", 'OBJ_DATA': "'NO'", 'TIME_TYPE': "'TDB'", 'TLIST': "'" + ','.join('%.7f' % j for j in jd_tdb) + "'"}
    r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, headers=UA, timeout=90).json()['result']
    return np.array([[float(v) for v in l.split(',')[2:5]] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')])
def pts(names):
    t = []; ra = []; de = []
    for n in names:
        for a, b, c in track.TR[n]: t.append(Time(a, scale='utc').tdb.jd); ra.append(b); de.append(c)
    return np.array(t), np.array(ra), np.array(de)
def unit(a, d): a, d = np.radians(a), np.radians(d); return np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
def model(x, t0, t, O):
    pos = orbit.propagate(x, t0, t); lt = np.zeros(len(t))
    for _ in range(4): d = pos(t - lt) - O; r = np.linalg.norm(d, axis=1); lt = r / orbit.C_AUD
    return np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360, np.degrees(np.arcsin(d[:, 2] / r)), r
def fit(t, ra, de, O, x0, t0, sig=20.0, prior_r=None):
    sc = np.array([1e-2] * 3 + [1e-5] * 3)
    def f(p):
        a, b, r = model(x0 + p * sc, t0, t, O); res = np.r_[(ra - a) * np.cos(np.radians(de)) * 3600 / sig, (de - b) * 3600 / sig]
        if prior_r is not None: res = np.r_[res, (r[0] - prior_r[0]) / prior_r[1]]
        return res
    p = np.zeros(6)
    for _ in range(40):
        r_ = f(p); J = np.zeros((len(r_), 6)); h = 0.02
        for i in range(6): dp = np.zeros(6); dp[i] = h; J[:, i] = (f(p + dp) - f(p - dp)) / (2 * h)
        st = np.linalg.lstsq(J, -r_, rcond=1e-10)[0]; lam = 1.0
        while lam > 1e-3:
            try:
                if (f(p + lam * st) ** 2).sum() <= (r_ ** 2).sum(): break
            except Exception: pass
            lam /= 2
        if lam <= 1e-3: break
        p = p + lam * st
        if abs(lam * st).max() < 1e-5: break
    r_ = f(p); return x0 + p * sc, float((r_ ** 2).sum()), J, sc
def start(t, ra, de, O, rho, i0, i1, t0):
    p1 = O[i0] + rho * unit(ra[i0], de[i0]); p3 = O[i1] + rho * unit(ra[i1], de[i1]); v = (p3 - p1) / (t[i1] - t[i0]); return np.r_[p1 + v * (t0 - t[i0]), v]
def helio_elements(x, t0):
    s, sv = get_body_barycentric_posvel('sun', Time(t0, format='jd', scale='tdb')); X = x[:3] - s.xyz.to_value(u.au); V = x[3:] - sv.xyz.to_value(u.au / u.d)
    eps = np.radians(23.4392911); Rm = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]]); r = Rm @ X; v = Rm @ V; mu = orbit.K2
    rn = np.linalg.norm(r); h = np.cross(r, v); ev = np.cross(v, h) / mu - r / rn; e = np.linalg.norm(ev); a = 1 / (2 / rn - v @ v / mu); inc = np.arccos(h[2] / np.linalg.norm(h)); nv = np.cross([0, 0, 1], h); node = np.arctan2(nv[1], nv[0]) % (2 * np.pi)
    peri = np.arccos(np.clip(nv @ ev / (np.linalg.norm(nv) * e), -1, 1)); peri = 2 * np.pi - peri if ev[2] < 0 else peri
    nu = np.arccos(np.clip(ev @ r / (e * rn), -1, 1)); nu = 2 * np.pi - nu if r @ v < 0 else nu
    if e < 1: E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2)); Mm = (E - e * np.sin(E)) % (2 * np.pi)
    else: Mm = np.nan
    return dict(epoch_jd_tdb=float(t0), a=float(a), e=float(e), i=float(np.degrees(inc)), node=float(np.degrees(node)), peri=float(np.degrees(peri)), M=float(np.degrees(Mm)), q=float(a * (1 - e)), r=float(rn))
if __name__ == '__main__':
    out = {}
    for names in (['S1'], ['S29'], ['S1', 'S29']):
        t, ra, de = pts(names); O = tess_pos(t); t0 = float(np.round(t[1], 1)); best = None
        for rho in (9, 11, 12, 13, 15):
            try: x, chi, J, sc = fit(t, ra, de, O, start(t, ra, de, O, rho, 0, 2, t0), t0, prior_r=(None if len(names) == 2 else (11.7 if names[0] == 'S1' else 12.3, 1.0)))
            except Exception as e: continue
            if best is None or chi < best[1]: best = (x, chi)
        x, chi = best; a, b, r = model(x, t0, t, O); el = helio_elements(x, t0)
        res = np.c_[(ra - a) * np.cos(np.radians(de)) * 3600, (de - b) * 3600]
        print('+'.join(names), 'chi2 %.2f (20 arcsec per point, %d numbers%s); distances %s au; elements' % (chi, 2 * len(t), '' if len(names) == 2 else ' + distance prior', np.round(r, 2)), {k: round(v, 4) for k, v in el.items()})
        print('   residuals (arcsec):', np.round(res, 1).tolist())
        out['+'.join(names)] = dict(state=x.tolist(), epoch_jd_tdb=t0, chi2=chi, elements_heliocentric=el, residuals_arcsec=res.tolist(), dist_au=r.tolist())
    json.dump(out, open(HERE + 'tess_orbits.json', 'w'), indent=1)
