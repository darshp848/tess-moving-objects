"""Session F: is a TESS track a designated object with a short arc?   ident.py "2026 ES136" TRACK.json OUT.json
TRACK.json: {"btjd": [...], "ra": [...], "dec": [...]} sky places seen from TESS (worker D's known.json "track").
One n-body orbit (nb.py) is fitted to (a) the MPC positions alone, (b) MPC positions and the TESS track together.
Rule (written before the first run, 24 Dec 2026): SAME OBJECT if in (b) every TESS place is within 21 arcsec (1 px) of the orbit, with a mean offset
below 10 arcsec, and the rms of the MPC positions grows by less than 0.15 arcsec against (a). Control: the same fit with the TESS track moved by
60 px (21 arcmin) in three directions must fail that rule. MPC places are taken from Earth's centre (error below 0.5 arcsec beyond 15 au); weights 0.5 arcsec (MPC), 6 arcsec (TESS)."""
import sys, json, math, re, numpy as np, requests, nb
from astropy.time import Time
from scipy.optimize import least_squares
UA = {'User-Agent': 'research-client'}
des, trk, outf = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
r = requests.get('https://data.minorplanetcenter.net/api/get-obs', json={'desigs': [des], 'output_format': ['OBS80']}, headers=UA, timeout=90).json()
obs = []
for l in r[0]['OBS80'].splitlines():
    if len(l) < 80 or l[14] in 'sSvVrR' or not l[15:19].strip().isdigit(): continue
    try:
        y, m, d = int(l[15:19]), int(l[20:22]), float(l[23:32]); t = Time(f'{y}-{m:02d}-{int(d):02d}', scale='utc').mjd + d % 1
        ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1)
        obs.append((Time(t, format='mjd', scale='utc').tdb.mjd, ra, de, l[77:80]))
    except ValueError: pass
obs.sort(); tm = np.array([o[0] for o in obs]); ram = np.array([o[1] for o in obs]); dem = np.array([o[2] for o in obs]); obm = nb.earth(tm)
print(des, len(obs), 'MPC positions', Time(tm.min(), format='mjd').iso[:10], 'to', Time(tm.max(), format='mjd').iso[:10], 'stations', sorted(set(o[3] for o in obs)))
tt = np.array(trk['btjd']) + 56999.5; rat = np.array(trk['ra']); det = np.array(trk['dec'])
q = dict(format='json', COMMAND="'-95'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'", TLIST="'" + ' '.join(f'{x + 2400000.5:.6f}' for x in tt) + "'", TLIST_TYPE="'JD'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'", CSV_FORMAT="'YES'", VEC_TABLE="'1'")
s = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, headers=UA, timeout=90).json()['result']; obt = np.array([[float(v) for v in l.split(',')[2:5]] for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
print('TESS minus Earth, au:', np.round(np.linalg.norm(obt - nb.earth(tt), axis=1), 5))
j = requests.get('https://ssd-api.jpl.nasa.gov/sbdb.api', params={'sstr': des, 'full-prec': 'true'}, headers=UA, timeout=60).json()['orbit']; e = {x['name']: float(x['value']) for x in j['elements']}; ep = float(j['epoch']) - 2400000.5
X, V = nb.from_elements(e['a'], e['e'], e['i'], e['om'], e['w'], e['ma']); sp, sv = nb.bodyv(10, ep); y0 = np.r_[X + sp, V + sv]; print('JPL orbit', j['orbit_id'], 'arc', j['data_arc'], 'd, a %.2f e %.3f i %.2f' % (e['a'], e['e'], e['i']))
allt = np.r_[tm, tt]
def model(y):
    f = nb.integrate(y[:3], y[3:], ep, allt, rtol=1e-10); a1, d1, _ = nb.observe(f, tm, obm); a2, d2, D = nb.observe(f, tt, obt)
    return ((a1 - ram + 180) % 360 - 180) * np.cos(np.radians(dem)) * 3600, (d1 - dem) * 3600, a2, d2, D
def fit(rt, dt, wt):
    def res(y): x1, y1, a2, d2, _ = model(y); return np.r_[x1 / .5, y1 / .5, ((a2 - rt + 180) % 360 - 180) * np.cos(np.radians(dt)) * 3600 * wt, (d2 - dt) * 3600 * wt]
    r = least_squares(res, y0, x_scale=np.r_[np.full(3, 1e-2), np.full(3, 1e-5)], xtol=1e-13, ftol=1e-13); x1, y1, a2, d2, D = model(r.x)
    E, N = ((a2 - rt + 180) % 360 - 180) * np.cos(np.radians(dt)) * 3600, (d2 - dt) * 3600; sp_, sv_ = nb.bodyv(10, ep); el = nb.elements(r.x[:3] - sp_, r.x[3:] - sv_)
    return dict(mpc_rms=float(np.sqrt(np.mean(np.r_[x1, y1] ** 2))), tess_E=[round(float(v), 1) for v in E], tess_N=[round(float(v), 1) for v in N], tess_max=float(np.hypot(E, N).max()), tess_mean=float(np.hypot(E.mean(), N.mean())), delta=float(D.mean()), elements={k: round(float(v), 4) for k, v in el.items()})
out = dict(designation=des, n_mpc=len(obs), mpc_span=[float(tm.min()), float(tm.max())], jpl=dict(orbit_id=j['orbit_id'], arc=j['data_arc'], a=e['a'], e=e['e'], i=e['i']))
out['mpc_only'] = fit(rat, det, 0.); out['joint'] = fit(rat, det, 1 / 6.)
same = lambda a, b: bool(b['tess_max'] < 21 and b['tess_mean'] < 10 and b['mpc_rms'] - a['mpc_rms'] < .15)
out['same_object'] = same(out['mpc_only'], out['joint']); out['controls'] = []
for pa in (30, 150, 270):
    dr, dd = 1260 * math.sin(math.radians(pa)), 1260 * math.cos(math.radians(pa)); c = fit(rat + dr / 3600 / np.cos(np.radians(det)), det + dd / 3600, 1 / 6.); c['pass'] = same(out['mpc_only'], c); c['pa'] = pa; out['controls'].append(c)
for k in ('mpc_only', 'joint'): print(k, json.dumps(out[k]))
print('SAME OBJECT:', out['same_object'], '| controls passing (must be 0):', sum(c['pass'] for c in out['controls']), [(round(c['mpc_rms'], 2), round(c['tess_max'])) for c in out['controls']])
json.dump(out, open(outf, 'w'), indent=1)
