"""Test of follow.py on known objects: a TESS-like peak (place wrong by about 5 arcsec, speed by about 0.02 px/day, distance by about 15%)
is made from the JPL Horizons track seen from TESS. Objects were chosen by brightness and field before any image was opened.
    python survey-p/follow_test.py make          writes survey-p/follow/test/NAME.json
    python survey-p/follow_test.py check NAME    distance of the JPL place from the cloud and from the hits"""
import sys, json, numpy as np
from follow import *
OBJ = dict(testA=('523794', 43, 1, 3, 21.7), testB=('469615', 42, 1, 2, 21.9), testC=('579077', 42, 1, 3, 22.1), testD=('576357', 42, 2, 3, 21.8))       # 2015 RR245, 2004 PT107, 2014 LP28, 2012 PV45
REAL = dict(realMA70=('523724',), realPT107=('469615',), realOB394=('501581',), realOkyrhoe=('52872',))       # peaks found by the blind search of 25 December 2026


def make():
    d = HERE / 'follow/test'; d.mkdir(parents=True, exist_ok=True)
    for i, (n, (q, s, c, k, V)) in enumerate(OBJ.items()):
        rg = np.random.default_rng(100 + i); f = known.field(s, c, k); w = known.wcs_of(f); H = known.horizons(q, False, f['t0'], f['t1']); x, y = known.sky2pix(w, H[1], H[2]); on = np.isfinite(x) & (x > 0) & (x < 2047) & (y > 0) & (y < 2047); u = known.sky2unit(np.median(H[1]), np.median(H[2])); O = known.tess(s); tb = H[0] + np.array([O(t) @ u for t in H[0]]) / core.C; tr = float((tb[0] + tb[-1]) / 2)
        vx, vy = np.polyfit(tb - tb.mean(), x, 1)[0], np.polyfit(tb - tb.mean(), y, 1)[0]; e = rg.normal(size=5); x0, y0 = np.interp(tr, tb, x), np.interp(tr, tb, y); D = float(np.median(H[5])); h = dict(x=float(x0 + e[0] * 5 / 21 / 2 ** .5), y=float(y0 + e[1] * 5 / 21 / 2 ** .5), vx=float(vx + e[2] * .02 / 2 ** .5), vy=float(vy + e[3] * .02 / 2 ** .5), delta=float(D * (1 + .15 * e[4])), z=9., V=float(np.median(H[3])))
        json.dump(dict(sector=s, cam=c, ccd=k, mode='slow' if np.hypot(vx, vy) < 6 else 'fast', tref=tr, note=f'made from JPL Horizons track of {q}, errors added', peaks=dict(fwd=[h])), open(d / f'{n}.json', 'w'), indent=1); print(n, q, 'V %.2f' % h['V'], 'rate %.2f px/day' % np.hypot(vx, vy), 'on chip', round(float(on.mean()), 2), 'errors', round((h['x'] - x0) * 21, 1), round((h['y'] - y0) * 21, 1), 'arcsec', round(h['vx'] - vx, 3), round(h['vy'] - vy, 3), 'px/day, distance', round(D, 1), '->', round(h['delta'], 1))


def truth(q, jd, code):
    import requests; r = fi.get('https://ssd.jpl.nasa.gov/api/horizons.api', dict(format='text', COMMAND=f"'{q};'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER=f"'{code}@399'", TLIST=' '.join(f"'{j:.6f}'" for j in jd), QUANTITIES="'1,9'", CSV_FORMAT="'YES'", ANG_FORMAT="'DEG'", EXTRA_PREC="'YES'"), ok=lambda z: '$$EOE' in z.text).text
    return np.array([[float(l.split(',')[3]), float(l.split(',')[4])] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')])


def check(n, tag='look'):
    q = {**OBJ, **REAL}[n][0]; P = json.load(open(out(n) / 'cloud.json')); C = cloud_of(P); R = json.load(open(out(n) / f'{tag}.json')) if (out(n) / f'{tag}.json').exists() else {}
    jd = [C.t0 + d for d in (-60, -40, -20, 0, 20, 40, 60)]; T = truth(q, jd, 'G96'); r, d, E, N = C.places(jd, ['G96'] * 7); rows = []
    for i in range(7): e, m = wrap(T[i, 0] - r[i]) * np.cos(np.radians(d[i])) * 3600, (T[i, 1] - d[i]) * 3600; c = np.cov(E[:, i], N[:, i]); v = np.array([e - E[:, i].mean(), m - N[:, i].mean()]); a, b, _ = ellipse(E[:, i], N[:, i]); rows.append([round(jd[i] - C.t0), round(e, 1), round(m, 1), round(a, 1), round(b, 1), round(float(np.sqrt(v @ np.linalg.solve(c, v))) / 2.45, 2)]); print('  day %+d: JPL minus cloud %.1f, %.1f arcsec; 95%% ellipse %.1f x %.1f; JPL place at %.2f of the ellipse' % tuple(rows[-1]))
    if R.get('hits'):
        for h in R['hits']: t = truth(q, [h['jd']], SITE[h['archive']])[0]; h['minus_jpl'] = [round(wrap(h['ra'] - t[0]) * np.cos(np.radians(t[1])) * 3600, 2), round((h['dec'] - t[1]) * 3600, 2)]; print('  hit', h['utc'], h['archive'], 'S/N', h['sn'], 'minus JPL', h['minus_jpl'], 'arcsec')
    dump(out(n) / 'check.json', dict(object=q, cloud=rows, hits=R.get('hits')))


if __name__ == '__main__': make() if sys.argv[1] == 'make' else check(*sys.argv[2:])
