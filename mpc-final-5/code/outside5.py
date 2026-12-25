"""Points 3, 4c and 7 of the task. The orbit from the file alone against (a) the measured places that were left out, (b) every old place with only the later nights fitted, (c) the TESS track of Sector 83.
  SPLITS=.. SPLITS_CACHE=.. python outside5.py CODE_OF_mpc-final-4 FILE.psv FOLDER_p4 cloud.json OUT.json"""
import sys, os, json, math, requests, numpy as np
sys.path.insert(0, sys.argv[1]); import run_splits as R; S = R.S
from scipy.stats import chi2 as CHI2; from scipy.interpolate import CubicSpline
f, D, cj, out = sys.argv[2:]; P = R.read(f); s = R.make(P); p, c0, cov = s.fit(); O = {}; LIM = CHI2.isf(.0027, 2)
def places(q, cv, utc, stn):
    t = S.Obj([utc], [stn], [0.], [0.], [1.], [1.], t0=s.t0); g = lambda z: S.model(z, s.F, s.o0, s.k0, t.jd, t.obs, S.PT, S.PP, S.MASS)[0]
    u = g(q); ra, de = math.degrees(math.atan2(u[1], u[0])) % 360, math.degrees(math.asin(u[2])); F = S.frame(ra, de); J = np.array([F[:2] @ (g(q + e) - g(q - e)) / 2 / h * S.AS for h, e in zip(s.STEP, np.diag(s.STEP))]).T; return ra, de, J @ cv @ J.T
def compare(q, cv, utc, stn, ra0, de0, er):
    ra, de, V = places(q, cv, utc, stn); m = np.array([(ra0 - ra) * math.cos(math.radians(de0)), de0 - de]) * 3600; M = V + np.diag(np.array(er) ** 2); x = float(m @ np.linalg.solve(M, m)); w = np.sqrt(np.linalg.eigvalsh(V))[::-1]
    return dict(utc=utc, stn=stn, predicted=[ra, de], miss_east=float(m[0]), miss_north=float(m[1]), miss=float(np.hypot(*m)), error_of_prediction_long_short=[float(v) for v in w], error_of_place=list(map(float, er)), chi2=x, sigma_2d=float(math.sqrt(x)), chance=float(CHI2.sf(x, 2)), region_3sigma_arcsec2=float(np.pi * LIM * np.sqrt(np.linalg.det(M))), cov_total=M.tolist())
# (a) positions left out: place of the second program if it has one there, else of the first; error the larger of the two
A = {}; B = {}
for k in ('first', 'first2', 'first3'): A.update({n: v for n, v in json.load(open(f'{D}/{k}.json')).items() if isinstance(v, dict)})
for k in ('', '2', '3'):
    for m in json.load(open(f'{D}/second/measured{k}.json')): B.setdefault(m['name'], []).append(m)
STN = lambda n: '645' if n.startswith('sdss') else 'T14' if n.startswith('cfht') else 'W84'
inn = {q['obsSubID'] for q in P}; rows = []
for n in sorted(set(A) | set(B)):
    if n in inn or n + '-N27' in A or n + '-N28' in A: continue
    utc = None; best = None
    for m in B.get(n, []) + B.get(n.rsplit('-', 1)[0], []):
        ra, de, V = places(p, cov, m['utc_mid'], STN(n)); utc = m['utc_mid']
        for z in m['sources']:
            d = math.hypot((z['ra'] - ra) * math.cos(math.radians(de)), z['dec'] - de) * 3600
            if d < 1.5 and (best is None or d < best[0]): best = (d, z, m['utc_mid'])
    a = A.get(n, {}); r = dict(image=n)
    if best is None and a.get('ra') is None: r['result'] = 'no source measured within 1.5 arcsec by either program, or not measurable'; r['utc'] = utc; rows.append(r); print(r); continue
    if best: z = best[1]; e2 = z.get('err_total_arcsec'); er = np.maximum(e2, a.get('rms') or e2); r.update(program='second', sn=[a.get('sn'), z['sn']], accepted=[a.get('accepted'), z.get('accepted')], **compare(p, cov, best[2], STN(n), z['ra'], z['dec'], er))
    else: r.update(program='first', sn=[a['sn'], None], **compare(p, cov, utc, STN(n), a['ra'], a['dec'], a['rms']))
    rows.append(r); print(n, r['sn'], r.get('accepted'), 'E %.2f N %.2f sig %.2f p %.3f' % (r['miss_east'], r['miss_north'], r['sigma_2d'], r['chance']))
O['left_out'] = rows; k = [r for r in rows if 'chi2' in r]; x = sum(r['chi2'] for r in k); O['left_out_together'] = dict(positions=len(k), chi2=x, numbers=2 * len(k), chance=float(CHI2.sf(x, 2 * len(k)))); print(O['left_out_together'])
# (b) old places from other nights
Y = np.array([t[:4] for t in s.utc]).astype(int); dy = np.array([t[:10] for t in s.utc])
def sub(name, m):
    g = s.fit(m, start=p) if name != 'late alone, own start' else s.fit(m); e = R.full(s, g[0], s.t0); r = dict(fit=name, positions=int(m.sum()), chi2=float(g[1]), dof=int(2 * m.sum() - 6), chance=float(CHI2.sf(g[1], 2 * m.sum() - 6)), a=e['a'], e=e['e'], places={})
    for i, q in enumerate(P):
        if not m[i] and q['obsTime'][:4] < '2010': r['places'][q['obsSubID']] = compare(g[0], g[2], q['obsTime'], q['stn'], float(q['ra']), float(q['dec']), (float(q['rmsRA']), float(q['rmsDec'])))
    # all old places at once, with the shared error of the prediction
    o = np.where((~m) & (Y < 2010))[0]; r['all_old_together'] = s.predict(g, o) if len(o) else None
    print(name, m.sum(), 'chi2 %.1f/%d a %.3f e %.4f' % (r['chi2'], r['dof'], r['a'], r['e'])); [print('  ', n, 'E %+.2f N %+.2f err %.2f x %.2f, %.2f sigma p %.2f area %.1f' % (z['miss_east'], z['miss_north'], *z['error_of_prediction_long_short'], z['sigma_2d'], z['chance'], z['region_3sigma_arcsec2'])) for n, z in r['places'].items()]
    if r['all_old_together']: print('   together chi2', r['all_old_together']['chi2'], 'p', r['all_old_together']['p'])
    return r
late = Y >= 2010; T14 = s.stn == 'T14'; O['old_places'] = [sub('2016 to 2024 alone', late), sub('late alone, own start', late), sub('2016 to 2024 and CFHT', late | T14), sub('2016 to 2024 and Sloan', late | (s.stn == '645'))] + [sub('all but ' + d, dy != d) for d in ('2000-09-03', '2001-09-11', '2001-09-19')]
# (c) TESS: barycentric times, place of the spacecraft from JPL Horizons
C = json.load(open(cj)); T = C['tess']; t, ra, de = (np.array(T[k]) for k in ('jd', 'ra', 'dec'))
r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND="'-95'", OBJ_DATA='NO', EPHEM_TYPE='VECTORS', CENTER="'@0'", START_TIME=f"'JD {t[0]-1:.4f}'", STOP_TIME=f"'JD {t[-1]+1:.4f}'", STEP_SIZE="'1 h'", REF_PLANE='FRAME', REF_SYSTEM='ICRF', OUT_UNITS='AU-D', VEC_TABLE='1', CSV_FORMAT='YES'), timeout=60).text
L = np.array([[float(z) for i, z in enumerate(l.split(',')[:5]) if i != 1] for l in r[r.index('$$SOE') + 5:r.index('$$EOE')].strip().splitlines()]); X = CubicSpline(L[:, 0], L[:, 1:])
Fi = np.array([S.frame(a, d) for a, d in zip(ra, de)]); ts = t - np.einsum('ij,ij->i', X(t), Fi[:, 2]) / S.C; ob = X(ts)
def off(z): u = S.model(z, s.F, s.o0, s.k0, ts, ob, S.PT, S.PP, S.MASS); q = np.einsum('ijk,ik->ij', Fi, u); return -q[:, :2] / q[:, 2:] * S.AS
d = off(p); G = np.c_[np.ones(3), ts - ts.mean()]; iv = np.linalg.inv(G.T @ G); K = np.linalg.lstsq(G, d, rcond=None)[0]; J = np.stack([(off(p + e) - off(p - e)).ravel() / 2 / h for h, e in zip(s.STEP, np.diag(s.STEP))], 1); Vp = J @ cov @ J.T
O['tess_sector_83'] = q = dict(z=C['z'], track_minus_orbit_per_point_arcsec=d.tolist(), mid_arcsec=K[0].tolist(), distance_mid_arcsec=float(np.hypot(*K[0])), speed_difference_arcsec_per_day=K[1].tolist(), error_of_orbit_arcsec=float(np.sqrt(np.diag(Vp).max())), pixel_arcsec=21.)
for sg in (8., 4.):
    M = Vp + np.eye(6) * sg ** 2; x = float(d.ravel() @ np.linalg.solve(M, d.ravel())); e = np.sqrt(np.diag(iv)) * sg; q[f'with_{sg:.0f}_arcsec_per_point'] = dict(chi2=x, numbers=6, chance=float(CHI2.sf(x, 6)), sigma_mid=(K[0] / e[0]).tolist(), sigma_speed=(K[1] / e[1]).tolist())
print(json.dumps(q)); json.dump(O, open(out, 'w'), indent=1)
