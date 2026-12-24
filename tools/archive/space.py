"""Hubble (ESA archive) and Spitzer (IRSA, SHA) images near the path. List only. python space.py ORBIT.json"""
import sys, json, requests, numpy as np, eph, csv, io, collections, time; from concurrent.futures import ThreadPoolExecutor
o = json.load(open(sys.argv[1])); F = eph.integrate(np.array(o['state']), o['epoch'], 2451500, 2461420); at = lambda j: [np.ravel(v) for v in eph.sky(F, np.atleast_1d(j), '568')[:2]]
def get(u, p):
    for k in range(4):
        try:
            z = requests.get(u, params=p, timeout=60)
            if z.ok: return z.text
            e = str(z.status_code) + z.text[:100]
        except requests.RequestException as x: e = type(x).__name__
        time.sleep(1.5 + 2 * k)
    return 'ERR ' + e
def hst(y):
    r, d = at(np.arange(y - 5, y + 188, 10.)); t = get('https://hst.esac.esa.int/tap-server/tap/sync', dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=f"select obs_id,instrument_name,t_min,t_exptime,s_ra,s_dec from ivoa.obscore where s_ra between {r.min()-.1:.4f} and {r.max()+.1:.4f} and s_dec between {d.min()-.1:.4f} and {d.max()+.1:.4f} and t_min between {y-2400000.5:.1f} and {y+183-2400000.5:.1f}")); return t if t.startswith('ERR') else [(v['instrument_name'], float(v['t_min']) + 2400000.5, float(v['t_exptime'] or 0), float(v['s_ra']), float(v['s_dec']), v['obs_id']) for v in csv.DictReader(io.StringIO(t))]
def rep(nm, R, lim, at=at):
    bad = [r for r in R if isinstance(r, str)]; L = sorted({v for r in R if not isinstance(r, str) for v in r}); K = []
    for v in L:
        a, d = at(v[1]); s = float(np.hypot((v[3] - a[0]) * np.cos(np.radians(d[0])), v[4] - d[0]))
        if s < lim: K.append((v[0], round(v[1], 3), v[2], round(s * 60, 1), v[5]))
    print(nm, 'queries', len(R), 'failed', len(bad), bad[:1], 'in the box', len(L), 'within', lim * 60, "':", len(K), K[:8], flush=True)
with ThreadPoolExecutor(3) as ex: rep('HST', list(ex.map(hst, np.arange(2451545., 2461399., 183.))), .1)
def spitzer():
    z = get('https://ssd.jpl.nasa.gov/api/horizons.api', dict(format='text', COMMAND="'-79'", OBJ_DATA='NO', EPHEM_TYPE='VECTORS', CENTER="'500@0'", REF_PLANE='FRAME', START_TIME="'2003-09-01'", STOP_TIME="'2020-01-30'", STEP_SIZE="'10d'", OUT_UNITS="'AU-D'", VEC_TABLE='1', CSV_FORMAT='YES')); L = [l.split(',') for l in z.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]; return np.array([[float(v) for v in (l[0], *l[2:5])] for l in L])
SP = spitzer(); print('Spitzer states', len(SP), 'distance from the Earth 2019: %.2f au' % np.linalg.norm(SP[-1, 1:] - eph.observer(np.array([SP[-1, 0]]), '568')[0][:3]))
def ats(j):
    j = np.atleast_1d(j); o_ = np.array([np.interp(j, SP[:, 0], SP[:, k]) for k in (1, 2, 3)]).T; lt = np.full(len(j), .2)
    for _ in range(3): v = F(eph.utc2tdb(j) - lt)[0] - o_; lt = np.linalg.norm(v, axis=1) / 173.1446327
    return np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360, np.degrees(np.arcsin(v[:, 2] / np.linalg.norm(v, axis=1)))
def spz(y):
    a, d = ats(y + 10); q = f"circle {a[0]:.4f} {d[0]:.4f} 0.9"; t = get('https://irsa.ipac.caltech.edu/SIA', dict(COLLECTION='spitzer_sha', POS=q, TIME=f'{y-2400000.5:.1f} {y+20-2400000.5:.1f}', RESPONSEFORMAT='CSV', MAXREC=4000))
    if t.startswith('ERR'): return t
    try: return [(v['instrument_name'], float(v['t_min']) + 2400000.5, float(v['t_exptime'] or 0), float(v['s_ra']), float(v['s_dec']), v.get('obs_id', '')) for v in csv.DictReader(io.StringIO(t))]
    except (KeyError, ValueError) as e: return 'ERR ' + repr(e) + t[:200]
with ThreadPoolExecutor(1) as ex: rep('Spitzer', list(ex.map(spz, np.arange(2452880., 2458870., 20.))), .2, ats)
