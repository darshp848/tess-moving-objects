"""DECam CCD images from the Legacy Surveys viewer (rule 2). No target output.  dec.py get ORBIT : loads the CCDs of the test nights and of other nights at the middle of the orbits; writes dec.json"""
import run, sys, json, pickle, numpy as np
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
from zs import D0, f
NIGHTS = {'181005': ['c4d_181005_065524', 'c4d_181005_065715', 'c4d_181005_070501', 'c4d_181005_070613'], '181101': ['c4d_181101_060803', 'c4d_181101_084644'], '190915': ['c4d_190915_084933'], '191008': ['c4d_191008_090544'], '191009': ['c4d_191009_085824']}
if __name__ == '__main__':
    h, S = pickle.load(open(D0 / sys.argv[2], 'rb')); C = f.Cloud(S, 400, -830, 10, h=4.); X = {x['exposure'][:17]: x for x in json.load(open(D0 / 'declist.json'))}; J = {}; jobs = []
    for n, L in NIGHTS.items():
        x = X[L[0]]; U = C.at(x['t'], 'decam'); E, N = f.offsets(U, x['ra'], x['de']); k = np.argsort(E); O = {}
        for q in (.5,):
            i = k[int(q * len(k))]; r, d = x['ra'] + E[i] / 3600 / np.cos(np.radians(x['de'])), x['de'] + N[i] / 3600
            for c, ref in sorted({v for s in ((0, 0), (.006, .006), (.006, -.006), (-.006, .006), (-.006, -.006)) for v in f.legacy_at(r + s[0], d + s[1], 'ls-dr10')}): O.setdefault(c, [ref, 0]); O[c][1] += 1
        J[n] = dict(mine={r: [c for c, (ref, _) in O.items() if ref == r] for r in L}, other={c: (ref, m) for c, (ref, m) in O.items() if ref[4:10] != n}, ra=x['ra'], de=x['de'], t={r: X[r]['t'] for r in L}, filt={r: X[r]['filt'] for r in L}, exptime={r: X[r]['exptime'] for r in L}); jobs += [c for c in O]; print(n, J[n]['mine'], 'others', len(J[n]['other']), sorted({v[0][4:10] for v in J[n]['other'].values()}), flush=True)
    json.dump(J, open(D0 / 'dec.json', 'w'))
    def one(c):
        for k in range(3):
            try: a, w = f.ccd_image(c, 'ls-dr10', D0 / 'dec'); return c, a.shape
            except Exception as e: x = str(e)[:80]
        return c, x
    with ThreadPoolExecutor(4) as p:
        for i, r in enumerate(p.map(one, sorted(set(jobs)))): print(i, *r, flush=True)
