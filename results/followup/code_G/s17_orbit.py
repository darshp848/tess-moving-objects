"""Session G: own n-body orbit of the S17 1-4 source. s17_orbit.py OBS.json OUT.json [free]
(The "held" part below starts badly and was replaced by s17_profile.py; use the word free to skip it.)
OBS.json: list of [mjd_utc, ra, dec, sigma_arcsec, name, site] (site 'ztf', 'mk' or 'geo'). TESS track (9 points, 6 arcsec each) from worker B's known.json, seen from TESS (JPL Horizons).
Free fit, then the same fit held to an ordinary orbit (e <= 0.35, 3.5 <= a <= 5.3 au) from many starts. n-body: session F's nb.py (Sun + 8 planets, DE440s)."""
import sys, json, math, numpy as np, requests
sys.path.insert(0, '../code_F'); sys.path.insert(0, '/root/work/g_s17/b')
import nb, archives as A
from astropy.time import Time
from scipy.optimize import least_squares
A.SITES['mk'] = (19.8255, -155.4761, 4139.)
def tdb(m): return Time(np.atleast_1d(m), format='mjd', scale='utc').tdb.mjd
def site(m, s): return nb.earth(tdb(m)) + (A.topo(s, tuple(np.atleast_1d(m))) if s != 'geo' else 0)
def tess():
    d = json.load(open('/root/work/g_s17/b/s0017_1_4_known.json')); h = min(d['fwd'], key=lambda h: abs(h['x'] - 1315.5)); t = h['track']; tt = np.array(t['btjd']) + 56999.5
    q = dict(format='json', COMMAND="'-95'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'", TLIST="'" + ' '.join(f'{x + 2400000.5:.6f}' for x in tt) + "'", TLIST_TYPE="'JD'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'", CSV_FORMAT="'YES'", VEC_TABLE="'1'")
    s = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, headers={'User-Agent': 'research-client'}, timeout=90).json()['result']; ob = np.array([[float(v) for v in l.split(',')[2:5]] for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
    return tt, np.array(t['ra']), np.array(t['dec']), ob
class Fit:
    def __init__(s, obs, ep, wt=6., use_tess=True):
        s.obs = obs; m = np.array([o[0] for o in obs]); s.t = tdb(m); s.ob = np.concatenate([site(o[0], o[5]) for o in obs]); s.ra = np.array([o[1] for o in obs]); s.de = np.array([o[2] for o in obs]); s.sg = np.array([o[3] for o in obs]); s.ep = ep
        if use_tess: tt, rt, dt, obt = tess(); s.t = np.r_[s.t, tt]; s.ob = np.r_[s.ob, obt]; s.ra = np.r_[s.ra, rt]; s.de = np.r_[s.de, dt]; s.sg = np.r_[s.sg, np.full(len(tt), wt)]
        s.n = len(obs)
    def res(s, y):
        f = nb.integrate(y[:3], y[3:], s.ep, np.r_[s.t, s.ep], rtol=1e-10); a, d, _ = nb.observe(f, s.t, s.ob); return np.r_[((a - s.ra + 180) % 360 - 180) * np.cos(np.radians(s.de)) * 3600 / s.sg, (d - s.de) * 3600 / s.sg]
    def el(s, y): sp, sv = nb.bodyv(10, s.ep); return nb.elements(y[:3] - sp, y[3:] - sv)
    def free(s, y0): r = least_squares(s.res, y0, x_scale=np.r_[np.full(3, 1e-3), np.full(3, 1e-5)], xtol=1e-14, ftol=1e-14); return r.x, float(2 * r.cost), np.linalg.inv(r.jac.T @ r.jac)
    def held(s, y0, emax=.35, alo=3.5, ahi=5.3, k=300.):
        def f(y):
            e = s.el(y); a = e['a'] if e['a'] > 0 else 1e3; return np.r_[s.res(y), k * max(e['e'] - emax, 0), k * max(alo - a, 0), k * max(a - ahi, 0)]
        r = least_squares(f, y0, x_scale=np.r_[np.full(3, 1e-3), np.full(3, 1e-5)], xtol=1e-13, ftol=1e-13, max_nfev=200); return r.x, float((s.res(r.x) ** 2).sum())
if __name__ == '__main__':
    obs = json.load(open(sys.argv[1])); FB = json.load(open('/root/work/g_s17/fitB.json')); ep = FB['epoch_mjd_tdb']; F = Fit(obs, ep); y, chi, cov = F.free(np.array(FB['state'])); n = F.n; r = F.res(y); N = len(F.t)
    print('FREE fit: chi2 %.2f for %d numbers (%d ground positions, 9 TESS points), 6 parameters' % (chi, 2 * N, n))
    for i, o in enumerate(obs): print('   %-28s E %+.2f N %+.2f arcsec (sigma %.2f)' % (o[4], r[i] * o[3], r[N + i] * o[3], o[3]))
    print('   TESS E', np.round(r[n:N] * 6, 1).tolist(), 'N', np.round(r[N + n:] * 6, 1).tolist()); e = F.el(y); print('   elements (heliocentric, ecliptic J2000, MJD %.3f TDB):' % ep, {k: round(float(v), 4) for k, v in e.items()})
    Y = np.random.default_rng(0).multivariate_normal(y, cov, 300); E = [F.el(q) for q in Y]; sd = {k: round(float(np.std([x[k] for x in E])), 4) for k in ('a', 'e', 'i', 'node', 'peri', 'q', 'r')}; print('   formal 1 sigma:', sd); print('   worker B (two-body):', {k: round(v, 4) for k, v in FB['elements'].items()})
    if len(sys.argv) > 3 and sys.argv[3] == 'free':
        json.dump(dict(obs=obs, chi2=chi, n_numbers=2 * N, epoch_mjd_tdb=ep, state=y.tolist(), cov=cov.tolist(), elements={k: float(v) for k, v in e.items()}, sigma=sd), open(sys.argv[2], 'w'), indent=1); sys.exit()
    # ordinary orbits: starts = circular-ish orbits through the mid place at distances 2.5 to 5 au from Earth, both senses of the free radial speed
    m0 = obs[len(obs) // 2]; u = np.array([math.cos(math.radians(m0[2])) * math.cos(math.radians(m0[1])), math.cos(math.radians(m0[2])) * math.sin(math.radians(m0[1])), math.sin(math.radians(m0[2]))]); best = None; rng = np.random.default_rng(1)
    for D in (2.2, 2.6, 3.0, 3.4, 3.8, 4.2, 4.6):
        for vr in (-1, 0, 1):
            t0 = tdb(m0[0])[0]; X = site(m0[0], m0[5])[0] + D * u; f = nb.integrate(y[:3], y[3:], ep, np.r_[t0, ep]); sp, sv = nb.bodyv(10, t0); R = X - sp; h = np.cross(R, np.cross(nb.ROT.T @ np.array([0, 0, 1.]), R)); h /= np.linalg.norm(h); vc = math.sqrt(nb.K2 / np.linalg.norm(R)); V = sv + vc * (h + .15 * vr * R / np.linalg.norm(R))
            g = nb.integrate(X, V, t0, np.r_[ep, t0]); dt = 1e-3; x0 = g(np.array([ep]))[0]; v0 = (g(np.array([ep + dt]))[0] - g(np.array([ep - dt]))[0]) / 2 / dt
            try: yh, ch = F.held(np.r_[x0, v0])
            except Exception as ex: continue
            eh = F.el(yh); print('   held start D %.1f vr %+d -> chi2 %.1f  a %.2f e %.3f i %.2f r %.2f' % (D, vr, ch, eh['a'], eh['e'], eh['i'], eh['r']), flush=True)
            if best is None or ch < best[0]: best = (ch, yh, eh)
    print('ORDINARY orbit (e <= 0.35, a 3.5 to 5.3): best chi2 %.1f against %.1f free; difference %.1f' % (best[0], chi, best[0] - chi), {k: round(float(v), 3) for k, v in best[2].items()})
    json.dump(dict(obs=obs, chi2=chi, n_numbers=2 * N, epoch_mjd_tdb=ep, state=y.tolist(), cov=cov.tolist(), elements={k: float(v) for k, v in e.items()}, sigma=sd, ordinary=dict(chi2=best[0], elements={k: float(v) for k, v in best[2].items()}, state=best[1].tolist())), open(sys.argv[2], 'w'), indent=1)
