"""P1 as a wide source: circles of 3, 5 and 10 arcsec added over all nights along one orbit, against sets with every night shifted on its own.
This sum was thought of after the single nights were read. python survey-p/follow/p1wide.py"""
import sys, pickle
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
from scipy.signal import fftconvolve
P = json.load(open(out('P1r2') / 'cloud.json')); C = cloud_of(P, n=1500, seed=4); M = [pickle.load(open(f, 'rb')) for f in sorted((fi.W / 'nights').glob('P1r2_*'))]; r, d, E, N = C.places([n['jd'] for n in M], [n['archive'] for n in M]); U = [(E[:, i] + wrap(r[i] - n['ra']) * np.cos(np.radians(n['dec'])) * 3600, N[:, i] + (d[i] - n['dec']) * 3600) for i, n in enumerate(M)]; R = {}; rg = np.random.default_rng(3)
for Rr in (3., 5., 10.):
    Y, W = [], []
    for n in M:
        f = np.nan_to_num(n['f']); w = np.isfinite(n['f']).astype(float); st = n['step']; r_ = int(Rr / st) + 1; g = np.mgrid[-r_:r_ + 1, -r_:r_ + 1] * st; k = np.hypot(*g) <= Rr; a, c = fftconvolve(f, k, 'same'), fftconvolve(w, k, 'same'); y = np.where(c > .5 * k.sum(), a / np.maximum(c, 1), np.nan); y -= np.nanmedian(y); sd = 1.4826 * np.nanmedian(abs(y)); s2 = 2 * (n['fwhm'] / 2.355) ** 2; sc = (Rr / 2) ** 2; m = (2 * np.pi * s2 * np.exp(-(g ** 2).sum(0) / 2 / (sc + s2)) / (2 * np.pi * (sc + s2)))[k].mean(); Y.append(np.clip(y / sd, -6, 6)); W.append(m / sd)      # W: sigma for a source of G 22
    W = np.array(W)
    def best(sh):
        a = b = 0.
        for n, y, w, (e, q), o in zip(M, Y, W, U, sh): i, j = [np.clip(np.rint((v + s - n['X'][0, 0]) / n['step']).astype(int), 0, len(y) - 1) for v, s in ((e, o[0]), (q, o[1]))]; z = y[j, i]; g = np.isfinite(z); a, b = a + np.where(g, z, 0) * w, b + g * w ** 2
        return float((a / np.sqrt(np.maximum(b, 1e-9))).max())
    s = best([(0, 0)] * len(M)); ct = []
    while len(ct) < 500:
        sh = []
        for u in U:
            while True:
                o = rg.uniform(-270, 270, 2)
                if np.hypot(*o) > 90: break
            sh.append(o)
        ct.append(best(sh))
    ct = np.array(ct); T = float(np.sqrt((W ** 2).sum())); R[f'{Rr:.0f}'] = dict(best_sum=round(s, 2), sets=500, as_good=int((ct >= s).sum()), median=round(float(np.median(ct)), 2), p99=round(float(np.percentile(ct, 99)), 2), sum_expected_at_G={str(g): round(T * 10 ** (.4 * (22 - g)), 1) for g in (21., 21.3, 21.6)}); print(Rr, R[f'{Rr:.0f}'])
dump(out('P1r2') / 'wide_sum.json', R)
