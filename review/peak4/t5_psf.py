"""How wide is the matched-filter map of a true point source? Autocorrelation of the real difference-image PSF, read with the
same bilinear step, for 80 random used images; compared with the Gaussian guess from the listed seeing."""
import numpy as np, json, re, io, time, requests, lib
from astropy.io import fits
from scipy.signal import fftconvolve
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from concurrent.futures import ThreadPoolExecutor
Z = np.load(lib.W + 'ex_final_all.npz'); rng = np.random.default_rng(3); idx = rng.choice(len(Z['t']), 80, replace=False, p=Z['map'][:, 1, 40, 40] / Z['map'][:, 1, 40, 40].sum())
S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'; g = np.arange(-10, 10.01, .25); GE, GN = np.meshgrid(g, g); k = np.hypot(GE, GN) <= 4
def one(i):
    nm = str(Z['name'][i]); m = re.match(r'ztf_(\d{4})(\d{4})(\d{6})_', nm)
    for t in range(4):
        try:
            r = S.get('https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/%s_diffimgpsf.fits' % (m[1], m[2], m[3], nm), timeout=(10, 40))
            if r.status_code == 200: break
        except requests.RequestException: pass
        time.sleep(3)
    else: return None
    p = fits.open(io.BytesIO(r.content))[0].data.astype(float); p /= p.sum(); ac = fftconvolve(p, p[::-1, ::-1], 'full'); c = ac.shape[0] // 2
    ox, oy = rng.uniform(-.5, .5, 2)           # random sub-pixel phase, bilinear read as in the stack (pixel 1.012")
    v = map_coordinates(ac, [c + oy + GN / 1.012, c + ox + GE / 1.012], order=1)
    q = least_squares(lambda q: q[0] * np.exp(-((GE[k] - q[1]) ** 2 + (GN[k] - q[2]) ** 2) / 2 / q[3] ** 2) - v[k], [v.max(), 0, 0, 1.3]).x
    return abs(q[3]), float(Z['seeing'][i]) * 1.012 / 2.3548 * np.sqrt(2), float(Z['map'][i, 1, 40, 40]), v / v.max()
with ThreadPoolExecutor(4) as ex: R = [r for r in ex.map(one, idx) if r is not None]
a = np.array([r[:3] for r in R]); mean_map = np.average(np.array([r[3] for r in R]), axis=0, weights=a[:, 2])
q = least_squares(lambda q: q[0] * np.exp(-((GE[k] - q[1]) ** 2 + (GN[k] - q[2]) ** 2) / 2 / q[3] ** 2) - mean_map[k], [1, 0, 0, 1.3]).x
out = dict(images=len(R), sigma_true_psf_median=float(np.median(a[:, 0])), sigma_gauss_guess_median=float(np.median(a[:, 1])), ratio_median=float(np.median(a[:, 0] / a[:, 1])), sigma_of_weighted_mean_profile=float(abs(q[3])))
print(out); json.dump(out, open('t5_psf.json', 'w'), indent=1)
