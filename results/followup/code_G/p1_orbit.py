"""Session G: own n-body orbit of p1 from ground positions (+ TESS track at low weight), using session F's nb.py (DE440s, Sun + 8 planets).
p1_orbit.py OBS.json [predict MJDUTC,...]   OBS.json: list of [mjd_utc_mid, ra, dec, sigma_arcsec, name]. Observer: CTIO (topocentric).
Start state: two-night fit of code_e (link_ground / follow_pair), then least squares on the barycentric state. Prints residuals, elements,
and predicted topocentric places with a 1 sigma ellipse from the covariance (linear)."""
import sys, json, pickle, numpy as np
sys.path.insert(0, '../code_e'); sys.path.insert(0, '../code_F'); sys.path.insert(0, '/root/work/fu13/b/tools/b'); sys.path.insert(0, '/home/user/tess-moving-objects')
import nb, archives as A
from astropy.time import Time
from scipy.optimize import least_squares
A.SITES['ctio'] = (-30.16606, -70.81489, 2215.)
def tdb(m): return Time(m, format='mjd', scale='utc').tdb.mjd
def site(m_utc): m = np.atleast_1d(m_utc); return nb.earth(tdb(m)) + np.array([A.topo('ctio', (float(x),))[0] for x in m])
def start(k='p1'):
    import link_ground as l, follow_pair as F, cloud as c
    N, o = l.run(k, log=False); o = sorted(o, key=lambda o: o['chi'])[0]; obs = [(N[o['im'][0]]['mjd'], *o['a'][:2]), (N[o['im'][1]]['mjd'], *o['q'][:2])]
    p0, ch, el, g, C, r = F.fitset(k, obs, np.array([o['p']])); P, S = F.places(k, g, p0, C, [58668.]); return S['bary'][0], S['jd'][0] - 2400000.5
def tess(k_x=868.5):
    h = min(json.load(open('/home/user/tess-moving-objects/results/part-c/s0013_1_3_slow_known.json'))['fwd'], key=lambda h: abs(h['x'] - k_x)); t = h['track']
    import requests; tt = np.array(t['btjd']) + 56999.5
    q = dict(format='json', COMMAND="'-95'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'", TLIST="'" + ' '.join(f'{x + 2400000.5:.6f}' for x in tt) + "'", TLIST_TYPE="'JD'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'", CSV_FORMAT="'YES'", VEC_TABLE="'1'")
    s = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, headers={'User-Agent': 'research-client'}, timeout=90).json()['result']; ob = np.array([[float(v) for v in l.split(',')[2:5]] for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
    return tt, np.array(t['ra']), np.array(t['dec']), ob
class Fit:
    def __init__(s, obs, y0, ep, tess_x=868.5, wt=12.):
        s.obs = obs; s.tm = np.array([o[0] for o in obs]); s.ra = np.array([o[1] for o in obs]); s.de = np.array([o[2] for o in obs]); s.sg = np.array([o[3] for o in obs]); s.ob = site(s.tm); s.tt_ = tdb(s.tm); s.ep = ep; s.wt = wt
        s.tt, s.rt, s.dt, s.obt = tess(tess_x) if wt else (np.zeros(0), np.zeros(0), np.zeros(0), np.zeros((0, 3)))
        r = least_squares(s.res, y0, x_scale=np.r_[np.full(3, 1e-2), np.full(3, 1e-5)], xtol=1e-14, ftol=1e-14); s.y = r.x; s.cov = np.linalg.inv(r.jac.T @ r.jac); s.chi = float(2 * r.cost)
    def sky(s, y, t_tdb, ob): f = nb.integrate(y[:3], y[3:], s.ep, np.r_[t_tdb, s.ep], rtol=1e-10); return nb.observe(f, t_tdb, ob)
    def res(s, y):
        a, d, _ = s.sky(y, np.r_[s.tt_, s.tt], np.r_[s.ob, s.obt]); n = len(s.tm); R = np.r_[s.ra, s.rt]; D = np.r_[s.de, s.dt]; w = np.r_[s.sg, np.full(len(s.tt), s.wt)]
        return np.r_[((a - R + 180) % 360 - 180) * np.cos(np.radians(D)) * 3600 / w, (d - D) * 3600 / w]
    def el(s): sp, sv = nb.bodyv(10, s.ep); return nb.elements(s.y[:3] - sp, s.y[3:] - sv)
    def predict(s, m_utc):
        m = np.atleast_1d(m_utc); t = tdb(m); ob = site(m); a0, d0, D = s.sky(s.y, t, ob); st = np.r_[np.full(3, 1e-5), np.full(3, 1e-8)]; J = []
        for k in range(6):
            y = s.y.copy(); y[k] += st[k]; a, d, _ = s.sky(y, t, ob); J.append(np.c_[(a - a0) * np.cos(np.radians(d0)) * 3600, (d - d0) * 3600] / st[k])
        J = np.stack(J, -1); out = []
        for i in range(len(m)):
            C = J[i] @ s.cov @ J[i].T; w, v = np.linalg.eigh(C); out.append(dict(mjd=float(m[i]), ra=float(a0[i]), dec=float(d0[i]), delta=float(D[i]), cov=C.tolist(), ax=[float(np.sqrt(w[1])), float(np.sqrt(w[0]))], pa=float(np.degrees(np.arctan2(v[0, 1], v[1, 1])) % 180)))
        return out
if __name__ == '__main__':
    obs = json.load(open(sys.argv[1])); st = '/root/work/g_p1/start.pkl'
    try: y0, ep = pickle.load(open(st, 'rb'))
    except FileNotFoundError: y0, ep = start(); pickle.dump((y0, ep), open(st, 'wb'))
    F = Fit(obs, np.array(y0), ep); n = len(obs); r = F.res(F.y); print('chi2 %.2f for %d ground + %d TESS numbers' % (F.chi, 2 * n, 2 * len(F.tt)))
    for i, o in enumerate(obs): print('   %s  E %+.2f N %+.2f arcsec (sigma %.2f)' % (o[4], r[i] * o[3], r[n + len(F.tt) + i] * o[3], o[3]))
    print('   TESS E', np.round(r[n:n + len(F.tt)] * F.wt, 1).tolist(), 'N', np.round(r[2 * n + len(F.tt):] * F.wt, 1).tolist()); e = F.el(); print('   heliocentric elements at MJD %.3f TDB:' % ep, {k: round(v, 4) for k, v in e.items()}); print('   barycentric ICRF state (au, au/d):', F.y.tolist())
    Y = np.random.default_rng(0).multivariate_normal(F.y, F.cov, 300); sp, sv = nb.bodyv(10, ep); E = [nb.elements(y[:3] - sp, y[3:] - sv) for y in Y]; print('   1 sigma:', {k: round(float(np.std([x[k] for x in E])), 4) for k in ('a', 'e', 'i', 'node', 'peri', 'r')})
    if len(sys.argv) > 2:
        for p in F.predict([float(x) for x in sys.argv[2].split(',')]): print('   predict MJD %.5f UTC: RA %.5f Dec %.5f  1 sigma %.1f x %.1f arcsec, long axis PA %.0f deg, delta %.2f au' % (p['mjd'], p['ra'], p['dec'], *p['ax'], p['pa'], p['delta']))
    json.dump(dict(obs=obs, chi2=F.chi, epoch_mjd_tdb=ep, state=F.y.tolist(), cov=F.cov.tolist(), elements=e), open(sys.argv[1].replace('.json', '_fit.json'), 'w'), indent=1)
