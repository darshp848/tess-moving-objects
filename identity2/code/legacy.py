"""Legacy Surveys single exposures (90Prime, Mosaic3, DECam) that may hold an object: places of an orbit bundle every 5 days, CCD lists from the viewer. legacy.py NAME PRIOR OUT"""
import sys, json, re, time, numpy as np, requests, core, ztf
from concurrent.futures import ThreadPoolExecutor
nm, pr, out = sys.argv[1:4]; C = ztf.cloud(nm); f = np.load(ztf.W / f'{nm}_{pr}.npz')['p']; X = ztf.states(f[:60], C['F'], C['o0']); SES = requests.Session(); L = {}
def place(jd):
    jd = np.atleast_1d(np.asarray(jd, float)); ob = core.ground(jd, '695'); t = core.utc2tdb(jd); Q = []
    for x in X: D = core.look(x, float(C['t0']), t, ob, core.P, core.MASS); Q.append(D / np.linalg.norm(D, axis=1)[:, None])
    Q = np.array(Q); m = Q[0]; e = np.stack([-m[:, 1], m[:, 0], 0 * m[:, 0]], 1); e /= np.linalg.norm(e, axis=1)[:, None]; n = np.cross(m, e); E, N = (Q * e).sum(2) * core.AS, (Q * n).sum(2) * core.AS; return np.degrees(np.arctan2(m[:, 1], m[:, 0])) % 360, np.degrees(np.arcsin(m[:, 2])), E.std(0), N.std(0)
if __name__ == '__main__':
    days = np.arange(2456658.8, 2460400, 5.); ra, de, se, sn = place(days); seen = {}; bad = []
    for i in range(0, len(days), 73): print(np.datetime64('1970-01-01') + int(days[i] - 2440587.5), 'RA %.3f Dec %.3f, 1 sigma %.1f x %.1f"' % (ra[i], de[i], se[i], sn[i]))
    cells = sorted({(round(a * 5) / 5, round(d * 5) / 5) for a, d in zip(ra, de)}); print(len(cells), 'cells')
    def one(c):
        for lay in ('ls-dr9-north', 'ls-dr10'):
            for k in range(5):
                try:
                    r = SES.get('https://www.legacysurvey.org/viewer/ccds/', params=dict(ralo=c[0] - .15, rahi=c[0] + .15, declo=c[1] - .12, dechi=c[1] + .12, layer=lay), timeout=60)
                    if r.ok: return lay, c, r.json()['polys']
                except (requests.RequestException, ValueError): pass
                time.sleep(2)
        return None, c, None
    with ThreadPoolExecutor(4) as p:
        for lay, c, r in p.map(one, cells):
            if r is None: bad.append(c); continue
            for q in r: L[q['name']] = dict(poly=q['radecs'], layer=lay)
    json.dump(dict(ccds=L, bad=bad), open(out, 'w')); from collections import Counter; print(len(L), 'CCDs', Counter(k.split()[0] for k in L), 'cells without answer', len(bad)); print(list(L)[:3], [k for k in L if 'mosaic' in k][:3], [k for k in L if 'decam' in k][:3])
