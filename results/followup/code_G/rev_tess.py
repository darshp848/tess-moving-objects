"""Reviewer: do the ground-only orbits (rev_fit.py) pass through the TESS tracks? TESS position from JPL Horizons (-95, vectors, centre 500@0).
Usage: rev_tess.py fit.json known.json out.json"""
import sys, json, re, numpy as np, requests; sys.path.insert(0, __file__.rsplit('/', 1)[0]); import rev_nb as N
F = json.load(open(sys.argv[1])); Kn = json.load(open(sys.argv[2])); T0 = 2458668.5; out = {}
def tess(jd):
    p = dict(format='text', COMMAND="'-95'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='VECTORS', CENTER="'500@0'", REF_PLANE='FRAME', OUT_UNITS='AU-D', VEC_TABLE='2', CSV_FORMAT='YES', TLIST=' '.join('%.6f' % j for j in jd))
    s = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=p, headers={'User-Agent': 'python-requests research-script'}, timeout=120).text
    b = s[s.index('$$SOE') + 5:s.index('$$EOE')]; R = [[float(x) for x in l.split(',')[2:8]] for l in b.strip().splitlines()]
    return np.array(R)
for o, x0 in (('p1', 868.5), ('p2', 994.7)):
    e = [e for e in Kn['fwd'] if abs(e['x'] - x0) < 2][0]; tr = e['track']; jd = np.array(tr['btjd']) + 2457000.; ra = np.array(tr['ra']); de = np.array(tr['dec'])
    V = tess(jd); O = V[:, :3]; y = np.array(F[o]['state'])
    geo = np.array([(N.K[0, 3].compute(j) + N.K[3, 399].compute(j)) / N.AU for j in jd]); print(o, 'TESS distance from Earth centre (au): %.5f to %.5f' % (np.linalg.norm(O - geo, axis=1).min(), np.linalg.norm(O - geo, axis=1).max()))
    for name, ob in (('from TESS', O), ('from Earth centre', geo)):
        r = N.resid(y, T0, jd, ob, ra, de); dt = jd - jd.mean(); sl = np.polyfit(dt, r, 1); sc = r - (np.outer(dt, sl[0]) + sl[1])
        print(o, name, ': track minus orbit, mean E %+.1f N %+.1f arcsec; rms per point about the mean E %.1f N %.1f; trend E %+.3f N %+.3f arcsec/day; rms about the line E %.1f N %.1f'
              % (r[:, 0].mean(), r[:, 1].mean(), r[:, 0].std(), r[:, 1].std(), sl[0][0], sl[0][1], sc[:, 0].std(), sc[:, 1].std()))
        if name == 'from TESS':
            for j, q in zip(jd, r): print('    BTJD %.2f  E %+6.1f N %+6.1f' % (j - 2457000, *q))
            c = N.radec(y, T0, jd, ob); rate = np.hypot((c[-1, 0] - c[0, 0]) * np.cos(np.radians(c[0, 1])), c[-1, 1] - c[0, 1]) * 3600 / (jd[-1] - jd[0]); tr_rate = np.hypot((ra[-1] - ra[0]) * np.cos(np.radians(de[0])), de[-1] - de[0]) * 3600 / (jd[-1] - jd[0])
            print('    mean rate over the sector: orbit %.2f, track %.2f arcsec/day' % (rate, tr_rate))
            out[o] = dict(res=r.tolist(), mean=[r[:, 0].mean(), r[:, 1].mean()], trend=sl[0].tolist(), rate_orbit=rate, rate_track=tr_rate)
json.dump(out, open(sys.argv[3], 'w'), indent=1)
