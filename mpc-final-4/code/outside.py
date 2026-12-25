"""Points 3 and 6 of the task: the orbit from the file alone against (a) the positions that were left out, (b) the TESS track of Sector 69; and the region of 1 October 2019 from all other nights.
  SPLITS=.. SPLITS_CACHE=.. python outside.py FILE.psv three/positions.json open/second/measured.json open/tracks.json OUT.json"""
import sys, os, json, math, requests, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import run_splits as R; S = R.S
from scipy.stats import chi2 as CHI2
f, pj, mj, tj, out = sys.argv[1:]; P = R.read(f); s = R.make(P); p, c0, cov = s.fit(); A = json.load(open(pj))['A35']; A = A['positions'] if isinstance(A, dict) else A
B = {m['name']: m for m in json.load(open(mj))['measurements'] if m['object'] == 'Q'}; inn = {q['obsSubID'] for q in P}; O = {}
def places(q, cv, utc, stn):
    t = S.Obj([utc], [stn], [0.], [0.], [1.], [1.], t0=s.t0); g = lambda z: S.model(z, s.F, s.o0, s.k0, t.jd, t.obs, S.PT, S.PP, S.MASS)[0]
    u = g(q); ra, de = math.degrees(math.atan2(u[1], u[0])) % 360, math.degrees(math.asin(u[2])); F = S.frame(ra, de); J = np.array([F[:2] @ (g(q + e) - g(q - e)) / 2 / h * S.AS for h, e in zip(s.STEP, np.diag(s.STEP))]).T; return ra, de, J @ cv @ J.T
rows = []
for a in A:
    if a['image'] in inn: continue
    c = math.cos(math.radians(a['dec_deg'])); e1 = np.array([a['rms_ra'], a['rms_dec']]); b = B.get(a['image']); e2 = a.get('code2_err') or (b and b['err_as']) or e1; er = np.maximum(e1, e2); d2 = np.array([a['code2_dra'], a['code2_ddec']])
    ra, de, V = places(p, cov, a['utc_mid'], a['stn']); m1 = np.array([(a['ra_deg'] - ra) * c, a['dec_deg'] - de]) * 3600; m2 = m1 + d2; r = dict(image=a['image'], utc=a['utc_mid'], predicted=[ra, de], error_of_prediction=[float(v) for v in np.sqrt(np.diag(V))], error_of_place=[float(v) for v in er], sn=[a['sn'], a.get('code2_sn') or (b and b['sn'])])
    for n, m in (('first', m1), ('second', m2)): M = V + np.diag(er ** 2); x = float(m @ np.linalg.solve(M, m)); r[n] = dict(east=float(m[0]), north=float(m[1]), arcsec=float(np.hypot(*m)), sigma=[float(v) for v in m / np.sqrt(np.diag(M))], chi2=x, chance=float(CHI2.sf(x, 2)))
    rows.append(r); print(r['image'], r['utc'][:10], 'S/N', r['sn'], 'pred err', np.round(r['error_of_prediction'], 3), *[(n, np.round([r[n]['east'], r[n]['north'], *r[n]['sigma']], 2), 'p %.3f' % r[n]['chance']) for n in ('first', 'second')])
O['left_out'] = rows; x = sum(r['second']['chi2'] for r in rows); O['left_out_together'] = dict(chi2=x, numbers=2 * len(rows), chance=float(CHI2.sf(x, 2 * len(rows)))); print(O['left_out_together'])
# doubtful nights: region from all other nights of the file
O['regions'] = {}
for k in ('c4d_191001_021333', 'OMEGA.2018-11-20T01:54:31.243', 'OMEGA.2018-11-20T01:59:15.684'):
    q = next(z for z in P if z['obsSubID'] == k); nt = q['obsTime'][:10]; m = np.array([t[:10] != nt for t in s.utc]); g = s.fit(m, start=p); ra, de, V = places(g[0], g[2], q['obsTime'], q['stn']); er = np.array([float(q['rmsRA']), float(q['rmsDec'])]); M = V + np.diag(er ** 2); d = np.array([(float(q['ra']) - ra) * math.cos(math.radians(de)), float(q['dec']) - de]) * 3600; lim = CHI2.isf(.0027, 2)
    O['regions'][k] = dict(predicted=[ra, de], cov_prediction=V.tolist(), cov_total=M.tolist(), miss=[float(v) for v in d], chi2=float(d @ np.linalg.solve(M, d)), one_sigma_prediction=[float(v) for v in np.sqrt(np.linalg.eigvalsh(V))[::-1]], area_3sigma_prediction_arcsec2=float(np.pi * lim * np.sqrt(np.linalg.det(V))), area_3sigma_total_arcsec2=float(np.pi * lim * np.sqrt(np.linalg.det(M)))); print(k, O['regions'][k])
# TESS. Track times are barycentric; the place of the spacecraft is from JPL Horizons.
T = next(o for o in json.load(open(tj)) if o['no'] == 'C76'); t = np.array(T['track']['btjd']) + 2457000; ra, de = [np.array(T['track'][k]) for k in ('ra', 'dec')]
r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND="'-95'", OBJ_DATA='NO', EPHEM_TYPE='VECTORS', CENTER="'@0'", START_TIME=f"'JD {t[0]-1:.4f}'", STOP_TIME=f"'JD {t[-1]+1:.4f}'", STEP_SIZE="'1 h'", REF_PLANE='FRAME', REF_SYSTEM='ICRF', OUT_UNITS='AU-D', VEC_TABLE='1', CSV_FORMAT='YES'), timeout=60).text
L = np.array([[float(z) for i, z in enumerate(l.split(',')[:5]) if i != 1] for l in r[r.index('$$SOE') + 5:r.index('$$EOE')].strip().splitlines()]); from scipy.interpolate import CubicSpline; X = CubicSpline(L[:, 0], L[:, 1:])
n = np.array([S.frame(a, d)[2] for a, d in zip(ra, de)]); ts = t - np.einsum('ij,ij->i', X(t), n) / S.C; ob = X(ts); Fi = np.array([S.frame(a, d) for a, d in zip(ra, de)])
def off(z): u = S.model(z, s.F, s.o0, s.k0, ts, ob, S.PT, S.PP, S.MASS); q = np.einsum('ijk,ik->ij', Fi, u); return -q[:, :2] / q[:, 2:] * S.AS
D = off(p); B2 = np.c_[np.ones(9), ts - ts.mean()]; K = np.linalg.lstsq(B2, D, rcond=None)[0]; iv = np.linalg.inv(B2.T @ B2); J = np.stack([np.linalg.lstsq(B2, (off(p + e) - off(p - e)) / 2 / h, rcond=None)[0].ravel() for h, e in zip(s.STEP, np.diag(s.STEP))], 1); Vp = J @ cov @ J.T
O['tess'] = dict(track_minus_orbit_mid_arcsec=K[0].tolist(), distance_mid_arcsec=float(np.hypot(*K[0])), speed_minus_orbit_arcsec_per_day=K[1].tolist(), per_point=D.tolist(), earth_to_spacecraft_arcsec_at_object=float(np.linalg.norm(ob[4] - S.earth(ts[4:5])[0]) * p[4] * S.AS), error_of_orbit=[float(v) for v in np.sqrt(np.diag(Vp))])
for sg in (12., 15.):
    e = np.sqrt(np.diag(iv)) * sg; x = float((K[0] ** 2).sum() / e[0] ** 2 + (K[1] ** 2).sum() / e[1] ** 2); O['tess'][f'with_{sg:.0f}_arcsec_per_point'] = dict(error_place=float(e[0]), error_speed=float(e[1]), sigma_place=(K[0] / e[0]).tolist(), sigma_speed=(K[1] / e[1]).tolist(), chi2_4_numbers=x, chance=float(CHI2.sf(x, 4)))
ph = np.linalg.norm(np.diff(np.c_[(ra) * np.cos(np.radians(de.mean())), de][[0, -1]], axis=0)) * 3600 / (t[-1] - t[0]); O['tess']['speed_of_track_arcsec_per_day'] = float(ph); print(json.dumps(O['tess'], indent=0))
json.dump(O, open(out, 'w'), indent=1)
