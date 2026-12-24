"""Does the MAST PRF match real stars? Isolated, unsaturated stars in ref.npy (one calibrated frame) are fitted with the model at a
free width factor, position, flux and flat background. python -m methods.prfwidth DIR"""
import search, json, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scipy.ndimage import maximum_filter, median_filter, affine_transform
from scipy.optimize import least_squares
from search import prf


def one(a):
    s, c, k, x, y, Z = a; A = prf.model(s, c, k, x, y); m = (np.array(A.shape) - 1) / 2; yy, xx = np.mgrid[-5:6, -5:6]; use = np.hypot(xx, yy) <= 4.3; e = np.sqrt(np.maximum(Z, 1) / 1500 + (.004 * Z.max())**2 + 4.)
    def mod(p):
        B = affine_transform(A, np.eye(2) / p[2], m - m / p[2], order=1); B = B / B.sum() * 81; S = prf.stamp(B, p[0], p[1])[0][use]; M = np.c_[S, np.ones(use.sum())] / e[use][:, None]; q = np.linalg.lstsq(M, Z[use] / e[use], rcond=None)[0]; return M @ q - Z[use] / e[use], q
    b = min((least_squares(lambda p: mod(p)[0], [u, v, 1.], diff_step=.02, bounds=([-1, -1, .5], [1, 1, 2])) for u, v in ((0, 0),)), key=lambda r: r.cost); f = mod(b.x)[1]; r = (mod(b.x)[0] * e[use]).std() / Z.max()
    return x, y, *b.x, f[0], r


if __name__ == '__main__':
    d = Path(sys.argv[1]); meta = json.load(open(d / 'meta.json')); R = np.load(d / 'ref.npy').astype('f8'); R -= median_filter(R[::8, ::8], 9).repeat(8, 0).repeat(8, 1); pk = (R == maximum_filter(R, 13)) & (R > 1500) & (R < 25000); Y, X = np.where(pk); J = []
    for x, y in zip(X, Y):
        if not (12 < x < 2035 and 12 < y < 2035): continue
        Z = R[y - 5:y + 6, x - 5:x + 6]; q = R[y - 8:y + 9, x - 8:x + 9].copy(); q[4:13, 4:13] = -9e9
        # isolated: nothing over 4% of the peak in the ring from 5 to 8 pixels
        if q.max() < .04 * Z.max(): J.append((meta['sector'], meta['cam'], meta['ccd'], float(x), float(y), Z))
    prf.raw(*J[0][:3]); r = np.random.default_rng(0); J = [J[i] for i in r.permutation(len(J))[:900]]
    with ProcessPoolExecutor(4) as p: O = np.array(list(p.map(one, J, chunksize=10)))
    g = O[O[:, 6] < .02]; print('isolated stars', len(J), 'good fits', len(g), 'width factor median %.3f' % np.median(g[:, 4]), 'quartiles', np.percentile(g[:, 4], [25, 75]).round(3)); print('by place on the chip (rows top to bottom y 0-2048, columns x):')
    print(np.array([[np.round(np.median(g[(g[:, 0] // 683 == i) & (g[:, 1] // 683 == j), 4]), 3) for i in range(3)] for j in range(3)]))
