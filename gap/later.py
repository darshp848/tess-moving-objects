"""In which later (or earlier) sectors does a track fall on a chip?  python -m gap.later sSSSS_1_34 N [S0 S1]   (N as in *_real_checked.json)"""
import json, sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'methods' / 'linktool'))
import ephem, link
from search import known as K
from .run import OUT
from concurrent.futures import ThreadPoolExecutor


def track(nm, n):
    h = json.load(open(OUT / f'{nm}_real_checked.json'))[n - 1]; P = []
    for t, ra, dec in h['sky']:
        tb = t + 2457000; u = link.unit(np.array([ra]), np.array([dec]))[0]; P.append([float(tb - ephem.tess(np.array([tb]))[0] @ u / link.C), ra, dec, 6.])
    return dict(id=f'{nm}-{n}', sector=int(nm[1:5]), points=P), h


def main(nm, n, s0=1, s1=96):
    T, h = track(nm, n); S = [s for s in sorted(K.mids()) if s0 <= s <= s1 and s != T['sector']]; U, dist = link.predict(T, [K.mids()[s] for s in S], n=600); print(len(U), 'orbits; distance (au)', np.percentile(dist, [5, 50, 95]).round(1)); res = []
    for j, s in enumerate(S):
        ra, dec = U[:, j].T
        with ThreadPoolExecutor(4) as p: F = dict(zip([(c, k) for c in range(1, 5) for k in range(1, 5)], p.map(lambda q: K.field(s, *q), [(c, k) for c in range(1, 5) for k in range(1, 5)]))) if s in K.sector_days() else {}
        for (c, k), f in F.items():
            hd = f['header']; m = K.sky2unit(np.array([hd['CRVAL1']]), np.array([hd['CRVAL2']])).ravel(); near = (K.sky2unit(ra, dec).reshape(3, -1).T @ m) > np.cos(np.deg2rad(16))
            if not near.any(): continue
            x, y = K.sky2pix(K.wcs_of(f), ra[near], dec[near]); on = (x > 0) & (x < 2047) & (y > 0) & (y < 2047); r = on.sum() / len(U)
            if r > .05: res.append(dict(sector=s, cam=c, ccd=k, share=round(float(r), 2), x=np.percentile(x[on], [5, 50, 95]).round().tolist(), y=np.percentile(y[on], [5, 50, 95]).round().tolist())); print(res[-1], flush=True)
    return res


if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]), *map(int, sys.argv[3:5]))
