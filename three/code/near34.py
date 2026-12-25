"""A34, table 1 of three/pred/A34.md: single DECam chips at predicted places. near34.py ORBITS.json chip:zp:band ..."""
import sys, os, json, numpy as np, imgs, tie, ours, path; from three_test import test; from concurrent.futures import ThreadPoolExecutor
S = os.environ['S']; K = os.environ.get('OBJ', 'A34'); FAC = float(os.environ.get('FAC', 1.5)); O = json.load(open(sys.argv[1])); J = json.load(open('../positions.json')); h, _ = path.H0(K, O[K], J)
def one(a):
    n, zp, b = a.split(':'); C = imgs.Chip(n, float(zp) - .13); tie.prepare(C, None, 60); q = path.geom(O[K], [C.mjd + 2400000.5], 'W84')[0]; refs = []
    P, _ = imgs.refs_for(q['ra'], q['dec'], C.mjd, b, 4)
    for p in P:
        try: refs.append(imgs.Chip(p[0]))
        except Exception as e: print('ref', p[0], repr(e)[:50])
    r = test(C, q, max(1.5, 3 * FAC * q['long']), max(1.5, 3 * FAC * q['short']), h + q['dm'] + path.COL[b], refs, b, n=300); x, y = C.pix(q['ra'], q['dec'])[0]; return a, q, r, (C.fwhm, C.nt, C.s.round(3).tolist(), [p[0] for p in P], [round(float(x)), round(float(y))], C.a.shape)
if __name__ == '__main__':
    for z in map(one, sys.argv[2:]): print(z[0], 'place %.6f %.6f sig %.2fx%.2f' % (z[1]['ra'], z[1]['dec'], z[1]['long'], z[1]['short']), 'fwhm %.2f gaia %d %s refs %s xy %s %s' % z[3]); s = z[2].pop('sources'); print('   ', json.dumps(z[2])); [print('      ', json.dumps(q)) for q in sorted(s, key=lambda q: -q['ok'])[:8]]
