"""A32 (TMOA32): orbit from the kept positions, checks, forecast test. Reads meas.json, final.json (kept list and errors); writes orbit.json. Needs orb.py (DE440s) in the same folder."""
import sys, os, json, numpy as np, urllib.request, urllib.parse
sys.path.insert(0, os.environ.get('ORB', os.path.dirname(os.path.abspath(__file__)))); import orb
from scipy.stats import chi2
from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
AS = [  # measured by GPT-6.3 Astra (Codex cloud), 24 Dec 2026, not by this program: expnum, band, UTC middle, RA, Dec, S/N, its own remark
 (968645, 'i', '2021-02-26T05:27:49.244', 189.434675, -30.445299, 9.5, ''), (968651, 'i', '2021-02-26T07:05:49.011', 189.432644, -30.445414, 17.1, 'cosmic-ray flag, neighbour 1.8 arcsec'),
 (1094157, 'i', '2022-05-10T23:43:44.608', 192.523985, -30.854179, 13.8, ''), (1275896, 'g', '2024-02-12T06:33:03.865', 207.331978, -33.480390, 29.8, ''), (1275908, 'g', '2024-02-12T07:17:23.949', 207.331796, -33.480793, 27.2, 'difference flag'),
 (1277052, 'r', '2024-02-17T06:48:15.206', 207.295389, -33.540815, 45.8, ''), (1277065, 'r', '2024-02-17T07:38:26.884', 207.295033, -33.541210, 44.0, 'difference flag'), (1378671, 'i', '2025-04-17T09:04:19.878', 212.000586, -34.024537, 9.1, ''),
 (1379134, 'r', '2025-04-18T08:41:20.070', 211.960737, -34.012139, 16.9, ''), (1379143, 'i', '2025-04-18T09:04:10.883', 211.960094, -34.011937, 16.5, ''), (1379148, 'z', '2025-04-18T09:16:47.552', 211.959722, -34.011825, 12.8, '')]
SA = 0.06   # assumed error per axis of those places (arcsec)
def site(mjd):
    """W84: longitude 289.19358, rho cos phi 0.865572, rho sin phi -0.499793"""
    t = Time(np.atleast_1d(mjd), format='mjd', scale='utc'); lo = np.radians(289.19358); R = 6378.137; loc = EarthLocation.from_geocentric(R * .865572 * np.cos(lo) * u.km, R * .865572 * np.sin(lo) * u.km, -R * .499793 * u.km); jd = t.tdb.jd
    return orb.earth(jd).T + loc.get_gcrs_posvel(t)[0].xyz.to_value(u.au).T, jd
class Fit(orb.Fit):
    """separate errors per axis"""
    def __init__(s, rows, jd0):
        P, jd = site([r[0] for r in rows]); orb.Fit.__init__(s, [(jd[k], P[k], r[1], r[2], 1.) for k, r in enumerate(rows)], jd0); s.e = np.array([[r[3], r[4]] for r in rows])
    def res(s, XX):
        q, dx, dy = orb.Fit.res(s, XX); return np.concatenate([dx / s.e[:, 0], dy / s.e[:, 1]], 1), dx, dy
def fit(rows, jd0, X0=None):
    F = Fit(rows, jd0); F.tries = []
    if X0 is None: F.best(dists=(17, 21, 30), it=40)
    else: F.solve(X0, it=30)
    q, dx, dy = F.res(F.X); F.rE, F.rN = -dx[0], -dy[0]; F.dof = 2 * len(rows) - 6; F.p = float(chi2.sf(F.chi2, F.dof)) if F.dof > 0 else np.nan; return F     # measured minus orbit
def ele(F, jd):
    """elements with formal errors from 400 samples"""
    rng = np.random.default_rng(3); T = orb.Traj(np.vstack([F.X, rng.multivariate_normal(F.X, F.cov, 200)]), F.jd0, jd - 40, jd + 40); i = np.argmin(abs(T.t - F.jd0)); E = [orb.elements(x, F.jd0) for x in T.S[i]]; return E[0], {k: float(np.nanstd([e[k] for e in E[1:]])) for k in E[0]}
def miss(F, mjd, ra, de, sE, sN):
    P, jd = site([mjd]); p = F.predict(jd, P)[0]; e = np.array([((ra - p['ra'] + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600, (de - p['dec']) * 3600]); V = np.array(p['cov']); C = V + np.diag([sE**2, sN**2]); return dict(dE=round(float(e[0]), 3), dN=round(float(e[1]), 3), pred_sE=round(float(V[0, 0]**.5), 3), pred_sN=round(float(V[1, 1]**.5), 3), pred_major=round(p['major'], 3), pred_minor=round(p['minor'], 3), pred_pa=round(p['pa'], 1), chi2=round(float(e @ np.linalg.solve(C, e)), 2), sigma=round(float(np.sqrt(e @ np.linalg.solve(C, e))), 2))
def hz(cmd, mjds, q='1', c='W84', extra={}):
    p = dict(format='text', COMMAND=f"'{cmd}'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER=f"'{c}@399'", TLIST=' '.join(f"'{m + 2400000.5:.8f}'" for m in mjds), TLIST_TYPE="'JD'", TIME_TYPE="'UT'", QUANTITIES=f"'{q}'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'", EXTRA_PREC="'YES'"); p.update(extra)
    t = urllib.request.urlopen(urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(p), headers={'User-Agent': 'astro-research-client/1.0'}), timeout=60).read().decode()
    if '$$SOE' not in t: raise RuntimeError(t[-300:])
    return [l.split(',') for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
def main():
    M = json.load(open('meas.json')); D = json.load(open('final.json')); out = {}; JD0 = 2458890.5     # near the middle of the arc
    row = lambda i: (M[i]['mjd_mid'], M[i]['ra'], M[i]['dec'], D['err'][i][0], D['err'][i][1]); kept = D['kept']; night = lambda i: i[4:10] if i[4:] != '190712_000349' else '190711'
    # known object first
    for cmd in () if '-k' in sys.argv else ('DES=2008 KV42;', 'DES=2010 BK118;'):
        try:
            H = hz(cmd, [M[i]['mjd_mid'] for i in kept], '1,19,20'); F = fit([(M[i]['mjd_mid'], float(h[3]), float(h[4]), *D['err'][i]) for i, h in zip(kept, H)], JD0); e, s = ele(F, JD0); V = hz(cmd, [JD0 - 2400000.5], extra=dict(EPHEM_TYPE="'ELEMENTS'", CENTER="'500@10'", TIME_TYPE="'TDB'", REF_PLANE="'ECLIPTIC'", OUT_UNITS="'AU-D'"))
            later = [miss(F, Time(a[2]).mjd, float(b[3]), float(b[4]), .001, .001) for a, b in zip(AS, hz(cmd, [Time(a[2]).mjd for a in AS]))]
            out['known ' + cmd] = dict(r=float(H[0][5]), chi2=F.chi2, max_res=float(max(abs(np.r_[F.rE, F.rN]))), a=e['a'], a_jpl=float(V[0][11]), e=e['e'], e_jpl=float(V[0][2]), i=e['i'], i_jpl=float(V[0][4]), forecast_2025=later[-1]); print(out['known ' + cmd], flush=True)
        except Exception as x: print('known', cmd, repr(x)[:300])
    allim = list(M); sets = {'reported': kept, **{k: v for k, v in D['sets'].items()}}
    for name, S in sets.items():
        F = fit([row(i) for i in S], JD0, None if name == 'reported' else X0); X0 = F.X; e, s = ele(F, JD0); nn = {}; r = dict(images=S, chi2=F.chi2, dof=F.dof, p=F.p, tries=F.tries, elements=e, sigma=s, state=F.X.tolist(), rms_E=float(np.sqrt((F.rE**2).mean())), rms_N=float(np.sqrt((F.rN**2).mean())), res={i: [float(a), float(b)] for i, a, b in zip(S, F.rE, F.rN)})
        if len({night(i) for i in S}) > 3:
            for n in sorted({night(i) for i in S}):
                G = fit([row(i) for i in S if night(i) != n], JD0, F.X); nn[n] = {i: miss(G, *row(i)) for i in S if night(i) == n}
        r['leave_out'] = nn; r['others'] = {i: miss(F, *row(i)) for i in allim if i not in S}; r['forecast'] = {str(a[0]): miss(F, Time(a[2]).mjd, a[3], a[4], SA, SA) for a in AS}; out[name] = r
        print('==', name, len(S), 'positions chi2 %.2f dof %d p %.3f rms %.3f %.3f' % (F.chi2, F.dof, F.p, r['rms_E'], r['rms_N'])); print('  ', {k: '%.4f+-%.4f' % (e[k], s[k]) for k in e}); print('   res', {k: np.round(v, 3).tolist() for k, v in r['res'].items()})
        for t, d in (('left out', {i: q for n in nn.values() for i, q in n.items()}), ('not used', r['others']), ('forecast', r['forecast'])):
            for i, q in d.items(): print('  ', t, i, q, flush=True)
        if name == 'reported':
            # epoch 2459320.0 for comparison with the older orbits, brightness, distance
            T = orb.Traj(F.X, JD0, F.lo, 2459400); X = T.S[:, 0]; i = np.argmin(abs(T.t - 2459320)); T2 = orb.Traj(X[i], T.t[i], 2459300, 2459340); 
            import scipy.interpolate as si; Y = np.array([si.interp1d(T.t[i - 4:i + 5], X[i - 4:i + 5, k], kind=8)(2459320.0) for k in range(6)]); r['elements_2459320'] = orb.elements(Y, 2459320.0); print('   at JD 2459320', r['elements_2459320']); HH = {}
            for j in S:
                P, jd = site([M[j]['mjd_mid']]); q = F.predict(jd, P)[0]; x = T.pos(jd - q['r'] / orb.C)[0, 0]; h = x - orb.body(10, jd[0]); d = x - P[0]; R, De = np.linalg.norm(h), np.linalg.norm(d); al = np.arccos(h @ d / R / De); ph = [np.exp(-A * np.tan(al / 2)**B) for A, B in ((3.33, .63), (1.87, 1.22))]; HH[j] = dict(r=R, delta=De, phase=float(np.degrees(al)), H=M[j]['mag'] - 5 * np.log10(R * De) + 2.5 * np.log10(.85 * ph[0] + .15 * ph[1]) if M[j].get('mag') and D['mag_ok'].get(j, True) else None, band=M[j]['band'])
            r['H'] = HH; print('   H', HH)
            # TESS tracks (sky places as seen from TESS), a comparison only
            for nm, tr in (('S10', json.load(open('s10.json'))), ('S37', json.load(open('s37.json')))):
                t = np.array(tr['btjd']) + 2457000.; P = orb.tess(t); a, b = np.radians(tr['ra']), np.radians(tr['dec']); U = np.c_[np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)]; ts = t - (P * U).sum(1) / orb.C; P = orb.tess(ts); g = F.predict(ts, P); r['tess_' + nm] = [[float((x - q['ra']) * np.cos(b_) * 3600), float((y - q['dec']) * 3600), q['major'], q['minor']] for x, y, b_, q in zip(tr['ra'], tr['dec'], b, g)]; print('   TESS', nm, np.round(r['tess_' + nm], 1).tolist())
        json.dump(out, open('orbit.json', 'w'), indent=1)
if __name__ == '__main__': main()
