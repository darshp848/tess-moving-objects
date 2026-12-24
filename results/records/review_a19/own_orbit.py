# copy of review_n1/own_orbit.py; one change: "hi >= EP" (was "hi > EP") so that a time equal to the epoch works
"""Reviewer, step 2. Own n-body orbit fit for N1 (Sun + Mercury..Neptune as point masses at DE440s places, scipy DOP853;
no code of search/orbit.py). Inputs: the ten TESS track points of the helper (o0.pkl: time, TESS place, RA, Dec, error),
my own four CFHT places (cfht_obj.json), and for some fits pseudo-places from the helper's ZTF orbit.
own_orbit.py O0.pkl DE440s.bsp"""
import sys, json, pickle, numpy as np
from scipy.integrate import solve_ivp; from scipy.optimize import least_squares
from jplephem.spk import SPK; from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
K = SPK.open(sys.argv[2]); AU = 149597870.7; CL = 173.144632674
GM = np.array([2.9591220828411956e-4, 4.9125001948893182e-11, 7.2434523326441187e-10, 8.9970113929473466e-10, 9.5495488297258119e-11, 2.8253458252257917e-7, 8.4597059933762903e-8, 1.2920265649682399e-8, 1.5243573478851939e-8])
IDS = (10, 1, 2, 3, 4, 5, 6, 7, 8)
def bodies(t): return np.array([K[0, i].compute(t) for i in IDS]) / AU
def rhs(t, s):
    d = bodies(t) - s[:3]; r = np.linalg.norm(d, axis=1); return np.r_[s[3:], (GM / r ** 3) @ d]
EP = 2458855.0
def orbit(x, lo, hi):
    f = solve_ivp(rhs, (EP, hi + 1), x, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True).sol if hi >= EP else None
    b = solve_ivp(rhs, (EP, lo - 1), x, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True).sol if lo < EP else None
    return lambda t: (f(t) if t >= EP else b(t))[:3]
def sky(x, obs):
    """obs: list of (jd_tdb, observer barycentric au). Returns RA, Dec (deg) with light time."""
    P = orbit(x, min(o[0] for o in obs) - 1, max(o[0] for o in obs)); out = []
    for jd, ob in obs:
        d = np.linalg.norm(P(jd) - ob)
        for _ in range(3): D = P(jd - d / CL) - ob; d = np.linalg.norm(D)
        out.append((np.degrees(np.arctan2(D[1], D[0])) % 360, np.degrees(np.arcsin(D[2] / d)), d))
    return np.array(out)
def earth_site(mjd_utc, site=(-155.4689, 19.8253, 4204.)):
    t = Time(mjd_utc, format='mjd', scale='utc'); jd = t.tdb.jd; g = (K[0, 3].compute(jd) + K[3, 399].compute(jd)) / AU
    if site: g = g + EarthLocation.from_geodetic(site[0] * u.deg, site[1] * u.deg, site[2] * u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
    return jd, g
def resid(x, D):
    s = sky(x, [(d[0], d[1]) for d in D]); return np.concatenate([[((s[i, 0] - d[2] + 180) % 360 - 180) * np.cos(np.radians(d[3])) * 3600 / d[4], (s[i, 1] - d[3]) * 3600 / d[4]] for i, d in enumerate(D)])
def fit(x0, D):
    sc = np.r_[np.full(3, 1e-4), np.full(3, 1e-7)]; r = least_squares(lambda p: resid(x0 + p * sc, D), np.zeros(6), x_scale=1., diff_step=1e-3, xtol=1e-12, ftol=1e-12); x = x0 + r.x * sc
    J = r.jac / sc; cov = np.linalg.inv(J.T @ J); return x, cov, r.fun
def elements(x):
    p, v = K[0, 10].compute_and_differentiate(EP); r = x[:3] - p / AU; w = x[3:] - v / AU; e = np.radians(23.4392911); R = np.array([[1, 0, 0], [0, np.cos(e), np.sin(e)], [0, -np.sin(e), np.cos(e)]]); r, w = R @ r, R @ w
    mu = GM[0]; h = np.cross(r, w); n = np.cross([0, 0, 1], h); ev = np.cross(w, h) / mu - r / np.linalg.norm(r); ec = np.linalg.norm(ev); a = 1 / (2 / np.linalg.norm(r) - w @ w / mu); inc = np.degrees(np.arccos(h[2] / np.linalg.norm(h))); node = np.degrees(np.arctan2(n[1], n[0])) % 360
    peri = np.degrees(np.arccos(np.clip(n @ ev / np.linalg.norm(n) / ec, -1, 1))); peri = 360 - peri if ev[2] < 0 else peri
    nu = np.degrees(np.arccos(np.clip(ev @ r / ec / np.linalg.norm(r), -1, 1))); nu = 360 - nu if r @ w < 0 else nu
    E = 2 * np.arctan(np.sqrt((1 - ec) / (1 + ec)) * np.tan(np.radians(nu) / 2)); M = np.degrees(E - ec * np.sin(E)) % 360
    return dict(a=a, e=ec, i=inc, node=node, peri=peri, M=M, q=a * (1 - ec), r=np.linalg.norm(r))
def el_err(x, cov, n=300):
    X = np.random.default_rng(2).multivariate_normal(x, cov, n); E = [elements(y) for y in X]; e0 = elements(x); return {k: (float(e0[k]), float(np.std([q[k] for q in E]))) for k in e0}
def show(name, x, cov, f, D, labels):
    print(f'--- {name}: chi2 {f @ f:.2f} for {len(f)} numbers, 6 free'); E = el_err(x, cov)
    print('  heliocentric ecliptic J2000 elements at JD %.1f TDB: ' % EP + ', '.join('%s %.5f +- %.5f' % (k, *E[k]) for k in E))
    print('  state (barycentric ICRF, au, au/day):', np.array2string(x, precision=12))
    for l, (a, b), d in zip(labels, f.reshape(-1, 2), D): print('   %-22s residual %+7.2f %+7.2f arcsec (error %.2f)' % (l, a * d[4], b * d[4], d[4]))
    return E
def predict(x, cov, obs, n=200):
    s0 = sky(x, obs); X = np.random.default_rng(5).multivariate_normal(x, cov, n); S = np.array([sky(y, obs) for y in X]); out = []
    for i in range(len(obs)):
        dx = ((S[:, i, 0] - s0[i, 0] + 180) % 360 - 180) * np.cos(np.radians(s0[i, 1])) * 3600; dy = (S[:, i, 1] - s0[i, 1]) * 3600; w, V = np.linalg.eigh(np.cov(dx, dy)); out.append((s0[i, 0], s0[i, 1], np.sqrt(w[1]), np.sqrt(w[0]), np.degrees(np.arctan2(V[0, 1], V[1, 1])) % 180, s0[i, 2]))
    return out
def off(ra, de, r0, d0): return ((ra - r0 + 180) % 360 - 180) * np.cos(np.radians(d0)) * 3600, (de - d0) * 3600
if __name__ == '__main__':
    R = '/home/user/tess-moving-objects/results/followup/'; ld = lambda f: (np.array(json.load(open(R + f))['bary_icrf_state_au_auday']), np.array(json.load(open(R + f))['cov']))
    x0, c0 = ld('n1_orbit0.json'); x3, c3 = ld('n1_orbit3.json'); x4, c4 = ld('n1_orbit4.json')
    TESS = [(float(o[0]), np.array(o[1]), float(o[2]), float(o[3]), float(o[4])) for o in pickle.load(open(sys.argv[1], 'rb'))[3]]; TL = ['TESS S20 pt %d' % i for i in range(5)] + ['TESS S47 pt %d' % i for i in range(5)]
    C = json.load(open('cfht_obj.json')); CF = []; CFL = []
    for k in ('r13', 'r14', 'z13', 'z14'):
        jd, g = earth_site(C[k]['mean_mjd']); CF.append((float(jd), g, C[k]['mean_ra_dec'][0], C[k]['mean_ra_dec'][1], 0.10)); CFL.append('CFHT ' + k + ' Dec 2009')
    out = {}
    # A. the helper's orbits moved with my integrator to my CFHT places (the CFHT nights are left out of orbit0 and orbit3)
    for nm, x, c in (('n1_orbit3 (helper: TESS + ZTF, no CFHT)', x3, c3), ('n1_orbit4 (helper: + CFHT r)', x4, c4)):
        pr = predict(x, c, [(d[0], d[1]) for d in CF]); print('--- ' + nm + ' at my CFHT places')
        for l, d, p in zip(CFL, CF, pr):
            dE, dN = off(d[2], d[3], p[0], p[1]); th = np.radians(p[4]); al = dE * np.sin(th) + dN * np.cos(th); ac = dE * np.cos(th) - dN * np.sin(th)
            print('   %-20s measured - predicted %+7.2f E %+7.2f N arcsec; 1 sigma %.1f x %.2f at PA %.0f; along %+.1f (%.2f sigma), across %+.2f (%.2f sigma of orbit, with 0.1 arcsec added %.2f)' % (l, dE, dN, p[2], p[3], p[4], al, al / p[2], ac, ac / p[3], ac / np.hypot(p[3], 0.1)))
            out.setdefault(nm, []).append(dict(obs=l, dE=dE, dN=dN, sig_major=p[2], sig_minor=p[3], pa=p[4], along=al, across=ac))
    # B. my fit: TESS + CFHT, no ZTF
    xB, cB, fB = fit(x0, TESS + CF); EB = show('B: TESS + CFHT (r and z, both nights), no ZTF; start = n1_orbit0', xB, cB, fB, TESS + CF, TL + CFL); out['B'] = dict(state=xB.tolist(), cov=cB.tolist(), chi2=float(fB @ fB), n=len(fB), elements=EB)
    # where B puts the object in the ZTF seasons, against the helper's orbit4 (which used ZTF)
    dates = ['2018-12-15', '2019-10-15', '2020-01-07', '2020-03-15', '2020-12-17', '2021-12-01', '2022-01-14', '2023-01-15', '2024-01-15', '2026-12-24']; ob = [earth_site(Time(d).mjd, None) for d in dates]; pB = predict(xB, cB, ob); p4 = sky(x4, ob); out['B_vs_orbit4'] = []
    print('  B against the helper orbit4 at ZTF dates (geocentre):')
    for d, a, b in zip(dates, pB, p4):
        dE, dN = off(b[0], b[1], a[0], a[1]); th = np.radians(a[4]); al = dE * np.sin(th) + dN * np.cos(th); ac = dE * np.cos(th) - dN * np.sin(th)
        print('   %s B: RA %.5f Dec %+.5f delta %.2f au, 1 sigma %.2f x %.2f arcsec PA %.0f; orbit4 - B: %+.2f E %+.2f N = along %+.2f (%.1f sigma) across %+.2f (%.1f sigma)' % (d, a[0], a[1], a[5], a[2], a[3], a[4], dE, dN, al, al / a[2], ac, ac / a[3])); out['B_vs_orbit4'].append(dict(date=d, ra=a[0], dec=a[1], delta=a[5], sig=[a[2], a[3]], pa=a[4], d_orbit4=[dE, dN]))
    # C. leave one CFHT night out of B
    for keep, leave, nm in (((0, 2), (1, 3), '13 Dec kept, 14 Dec predicted'), ((1, 3), (0, 2), '14 Dec kept, 13 Dec predicted')):
        xC, cC, fC = fit(x0, TESS + [CF[i] for i in keep]); pr = predict(xC, cC, [(CF[i][0], CF[i][1]) for i in leave]); print(f'--- C: TESS + CFHT {nm}: chi2 {fC @ fC:.2f}')
        for i, p in zip(leave, pr): dE, dN = off(CF[i][2], CF[i][3], p[0], p[1]); print('   %s measured - predicted %+.2f E %+.2f N; 1 sigma %.2f x %.2f PA %.0f' % (CFL[i], dE, dN, p[2], p[3], p[4])); out.setdefault('C', []).append(dict(case=nm, obs=CFL[i], dE=dE, dN=dN, sig=[p[2], p[3]]))
    # D. leave TESS out: CFHT + pseudo-places from the helper's ZTF orbit3 (mid-season, geocentre, 0.5 arcsec). Not my ZTF measurement.
    zd = ['2019-10-15', '2020-01-07', '2020-03-15', '2021-12-01']; zo = [earth_site(Time(d).mjd, None) for d in zd]; z3 = sky(x3, zo); ZT = [(float(o[0]), o[1], float(s[0]), float(s[1]), 0.5) for o, s in zip(zo, z3)]
    xD, cD, fD = fit(x4, ZT + CF); ED = show('D: no TESS: CFHT + 4 pseudo-places from the helper ZTF orbit3 (0.5 arcsec)', xD, cD, fD, ZT + CF, ['ZTF pseudo ' + d for d in zd] + CFL); rT = resid(xD, TESS)
    print('   TESS track points, measured - D prediction (arcsec):', np.round(-rT.reshape(-1, 2) * TESS[0][4], 1).tolist(), 'chi2 %.2f for 20 numbers (helper counts 14 independent)' % (rT @ rT)); out['D'] = dict(state=xD.tolist(), chi2_tess=float(rT @ rT), elements=ED, tess_resid=(-rT.reshape(-1, 2) * TESS[0][4]).tolist())
    json.dump(out, open('own_orbit.json', 'w'), indent=1)
