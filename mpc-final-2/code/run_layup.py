"""Second program: layup (Smithsonian, MIT licence; ASSIST + REBOUND, planets DE440, 16 asteroids, relativity). Runs in its own environment.
  python run_layup.py FILE.psv OUT.json EPOCH_JD_TDB [ENGINE]     fit with the errors of the file (weight_data='supplied'), no start given;
places at the reported times with layup's own `predict`, elements at EPOCH with ASSIST. No code shared with splits.py."""
import sys, json, math, argparse, numpy as np, tempfile, os
import rebound, assist, spiceypy as spice
from layup.orbitfit import orbitfit
from layup.predict import predict
from layup.utilities.file_io import CSVDataReader
from layup.utilities.cache_location import default_cache_dir
from scipy.stats import chi2 as CHI2
RT = 180 / np.pi; EPS = math.radians(84381.448 / 3600); RX = np.array([[1, 0, 0], [0, math.cos(EPS), math.sin(EPS)], [0, -math.sin(EPS), math.cos(EPS)]])
C = str(default_cache_dir()); eph = assist.Ephem(C + '/linux_p1550p2650.440', C + '/sb441-n16.bsp'); GM = 0.00029591220828411951


def read(f):
    P = []; h = None
    for l in open(f):
        c = [x.strip() for x in l.rstrip('\n').split('|')]
        if l[0] in '#!' or not l.strip(): continue
        if c[0] == 'permID': h = c
        else: P.append(dict(zip(h, c)))
    return sorted(P, key=lambda p: p['obsTime'])


def carry(x, t0, t1):
    sim = rebound.Simulation(); sim.add(x=x[0], y=x[1], z=x[2], vx=x[3], vy=x[4], vz=x[5]); sim.t = t0 - eph.jd_ref; ex = assist.Extras(sim, eph); sim.integrate(t1 - eph.jd_ref); p = sim.particles[0]; return np.array([p.x, p.y, p.z, p.vx, p.vy, p.vz])


def elements(x, t):
    s = eph.get_particle('sun', t - eph.jd_ref); r = RX @ (x[:3] - [s.x, s.y, s.z]); v = RX @ (x[3:] - [s.vx, s.vy, s.vz]); R = np.linalg.norm(r); h = np.cross(r, v); H = np.linalg.norm(h); ev = np.cross(v, h) / GM - r / R; e = np.linalg.norm(ev); a = 1 / (2 / R - v @ v / GM); n = np.array([-h[1], h[0], 0]); n /= np.linalg.norm(n)
    w = math.atan2(np.cross(n, ev) @ h / H, n @ ev); nu = math.atan2(np.cross(ev, r) @ h / H, ev @ r); M = None
    if e < 1: E = 2 * math.atan(math.sqrt((1 - e) / (1 + e)) * math.tan(nu / 2)); M = (E - e * math.sin(E)) * RT % 360
    return dict(a=a, e=e, i=math.acos(h[2] / H) * RT, node=math.atan2(n[1], n[0]) * RT % 360, peri=w * RT % 360, M=M, q=H * H / GM / (1 + e), r=R)


def main(f, out, ep, engine='cartesian', guess=None):
    P = read(f); ep = float(ep); nm = P[0]['trkSub']; t = tempfile.mktemp(suffix='.psv')
    open(t, 'w').write('provID|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat\n' + ''.join('|'.join([nm] + [p[k] for k in ('stn', 'obsTime')] + [f"{float(p['ra']):.7f}", f"{float(p['dec']):.7f}", p['rmsRA'], p['rmsDec'], 'Gaia3']) + '\n' for p in P))
    kw = dict(num_workers=1, primary_id_column_name='provID', weight_data='supplied', engine=engine); d = CSVDataReader(t, 'psv', primary_id_column_name='provID').read_rows(); r = orbitfit(d, None, **(kw | dict(engine='bk_native') if os.environ.get('FORCE') else kw)); how = 'no start given'      # FORCE: only the layout of this row is used, its numbers are replaced below
    if (int(r['flag'][0]) or os.environ.get('FORCE')) and guess:                             # started from the splits.py state made wrong by about 1 percent
        s = json.load(open(guess)); x = np.array(s['state']); g = np.random.default_rng(5); x[:3] *= 1 + g.normal(0, .01); x[3:] *= 1 + g.normal(0, .01, 3); q = r.copy()
        for k, v in zip(('x', 'y', 'z', 'xdot', 'ydot', 'zdot'), x): q[k] = v
        q['epochMJD_TDB'] = s['epoch_jd_tdb'] - 2400000.5; q['flag'] = 0; q['FORMAT'] = 'BCART_EQ'
        for i in range(6):
            for j in range(6): q[f'cov_{i}_{j}'] = float(i == j) * 1e-6
        r = orbitfit(d, None, initial_guess=q, **kw); how = 'own start failed or did not end in 13 minutes; started from a state wrong by about 1 percent'
    # layup can stop early (TMOA14: chi-square 231 at its first stop). For every object its own result is given back as start until chi-square stands still.
    hist = [float(r['csq'][0])]
    for _ in range(12):
        if int(r['flag'][0]): break
        g = r.copy(); n = orbitfit(d, None, initial_guess=g, **kw)
        if int(n['flag'][0]): hist.append(f"refit flag {int(n['flag'][0])}"); break
        r = n; hist.append(float(r['csq'][0]))
        if abs(hist[-1] - hist[-2]) < 1e-3: break
    q = r[0]; flag = int(q['flag']); x = np.array([float(q[k]) for k in ('x', 'y', 'z', 'xdot', 'ydot', 'zdot')]); cov = np.array([[float(q[f'cov_{i}_{j}']) for j in range(6)] for i in range(6)]); t0 = float(q['epochMJD_TDB']) + 2400000.5
    if flag: json.dump(dict(object=nm, flag=flag, engine=engine, how=how), open(out, 'w')); print(nm, engine, 'FAILED flag', flag); return
    from layup.utilities.data_processing_utilities import layup_furnish_spiceypy
    layup_furnish_spiceypy(C); jd = [spice.str2et(p['obsTime'].rstrip('Z')) / 86400 + 2451545.0 for p in P]; jf = spice.str2et('2027-02-01T00:00:00') / 86400 + 2451545.0; a = argparse.Namespace(onsky_data=False)
    pr = predict(r, [p['stn'] for p in P], jd, num_workers=1, args=a); pr = pr[np.argsort(pr['epoch_JD_TDB'], kind='stable')]; assert np.allclose(pr['epoch_JD_TDB'], jd, atol=1e-7, rtol=0)
    fu = predict(r, '500', [jf], num_workers=1, args=a)[0]
    ra, de = pr['ra_deg'], pr['dec_deg']; o = np.array([[float(p[k]) for k in ('ra', 'dec', 'rmsRA', 'rmsDec')] for p in P]); m = np.c_[((o[:, 0] - ra + 180) % 360 - 180) * np.cos(np.radians(o[:, 1])), o[:, 1] - de] * 3600; z = m / o[:, 2:]; c = float((z ** 2).sum()); dof = 2 * len(P) - 6
    X = carry(x, t0, ep); el = elements(X, ep); ks = ('a', 'e', 'i', 'node', 'peri', 'M', 'q', 'r'); G = []
    for j in range(6):
        h = (1e-6, 1e-8)[j > 2]; e = np.zeros(6); e[j] = h; A, B = elements(carry(x + e, t0, ep), ep), elements(carry(x - e, t0, ep), ep); G.append([((A[k] - B[k] + 180) % 360 - 180 if k in ('node', 'peri', 'M') else A[k] - B[k]) / 2 / h for k in ks])
    G = np.array(G); sd = np.sqrt(np.maximum(np.diag(G.T @ cov @ G), 0))
    json.dump(dict(object=nm, program='layup 1.1.0', engine=engine, how=how, chi2_after_each_pass=hist, flag=flag, chi2_reported=float(q['csq']), chi2=c, dof=dof, chance=float(CHI2.sf(c, dof)), rms=float(np.sqrt((m ** 2).mean())), max_sigma=float(abs(z).max()), epoch_jd_tdb=ep, elements=el, sigma=dict(zip(ks, map(float, sd))), state_barycentric_icrf=X.tolist(),
        lines=[dict(obsTime=p['obsTime'], stn=p['stn'], ra=float(b), dec=float(e), sig_e=float(u[0]), sig_n=float(u[1])) for p, b, e, u in zip(P, ra, de, z)], place_2027_02_01=dict(ra=float(fu['ra_deg']) % 360, dec=float(fu['dec_deg']), err_long=float(fu['a_arcsec']))), open(out, 'w'), indent=1)
    print(nm, engine, how, [h if isinstance(h, str) else round(h, 3) for h in hist], 'chi2 %.2f (layup says %.2f) dof %d p %.3f max %.2f' % (c, float(q['csq']), dof, CHI2.sf(c, dof), abs(z).max()), 'a %.4f e %.5f q %.4f' % (el['a'], el['e'], el['q']))


if __name__ == '__main__': main(*sys.argv[1:])
