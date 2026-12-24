"""Check of the predictor: (a) TESS tracks, (b) known numbered distant objects against Horizons from W84 (DECam) over 2013 to 2025, start state from Horizons vectors at T0."""
import sys, json, numpy as np, requests, time; sys.path[:0] = ['/home/user/pairA_data/linker/tools/c', '/home/user/pairA_data/code']
import orb, link, ephem
J = json.load(open('/home/user/pairA_data/tracks.json')); Z = np.load('/home/user/pairA_data/cloud.npz'); X, V = Z['X'], Z['V']; b = np.argmin(Z['chi2'])
for t in J['tracks']:
    L = t['line']; tt = np.linspace(L['start'], L['stop'], 9); O = ephem.tess(tt); r, d, D = orb.seen(X, V, tt, O); f = link.frame_at(L['ra'], L['dec']); res = []
    for k in range(len(X)): y = link.plane(link.unit(r[k], d[k]), f) * link.AS; k1 = np.polyfit(tt - tt.mean(), y, 1); res.append(np.r_[k1[1], k1[0] - [L['rate_ra'], L['rate_dec']]])
    res = np.array(res); print('TESS track at JD %.2f: orbit minus track, place E N ("), rate E N ("/d): best orbit' % tt.mean(), res[b].round(2), 'cloud mean', res.mean(0).round(2), 'sd', res.std(0).round(2))
def hz(**k):
    q = dict(format='json', OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", CSV_FORMAT="'YES'"); q.update({a: f"'{v}'" for a, v in k.items()}); 
    for k_ in range(5):
        try: s = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, timeout=60, headers={'User-Agent': 'python-requests'}).json()['result']; break
        except Exception as e: print('  retry', type(e).__name__, flush=True); time.sleep(4 * (k_ + 1)); s = ''
    if '$$SOE' not in s: raise RuntimeError(s[-300:])
    return [l.split(',') for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
jds = np.array([2456600.6, 2457300.7, 2458000.6, 2458700.8, 2459080.7, 2459500.6, 2460170.7, 2460900.7])
for n in ('10199;', '8405;', '95626;'):
    v = [float(q) for q in hz(COMMAND=n, EPHEM_TYPE='VECTORS', CENTER='500@0', TLIST='2458339.5', VEC_TABLE='2', REF_PLANE='FRAME', OUT_UNITS='AU-D')[0][2:8]]; time.sleep(1)
    o = hz(COMMAND=n, EPHEM_TYPE='OBSERVER', CENTER='W84@399', QUANTITIES='1,20', TLIST=' '.join(f'{j:.6f}' for j in jds), ANG_FORMAT='DEG', EXTRA_PREC='YES'); tt, O = orb.ctio(jds); r, d, D = orb.seen(np.array([v[:3]]), np.array([v[3:]]), tt, O)
    R, E = np.array([[float(q[3]), float(q[4])] for q in o]).T; print(n, 'dist', D[0].round(1), 'mine minus JPL, E N arcsec:', ((r[0] - R) * np.cos(np.radians(E)) * 3600).round(3), ((d[0] - E) * 3600).round(3), flush=True); time.sleep(1)
