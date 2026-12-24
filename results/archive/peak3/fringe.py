"""Fringe frame of LCO camera fa12, i filter, from 36 images of other fields (2020); amplitude fitted in each image of 2020-06-12."""
import glob, numpy as np
from astropy.io import fits; from scipy.ndimage import uniform_filter, gaussian_filter, binary_dilation
P = '/tmp/claude-0/s/710951617327/scratchpad/p3/'
def flat(a, bad, L=201):
    sky = np.median(a[~bad]); sd = 1.4826 * np.median(abs(a[~bad] - sky)); d = np.where(bad, 0, a - sky); src = binary_dilation(gaussian_filter(np.clip(d, -5 * sd, 30 * sd), 2.) > 1.2 * sd, iterations=5) | bad; g = (~src).astype(float); bg = uniform_filter(np.where(src, 0, d), L) / np.maximum(uniform_filter(g, L), .1); return d - bg, src, sd
def template(x0=2700, y0=1000, y1=2800, sy=2., sx=2.):
    D, M = [], []
    for fn in sorted(glob.glob(P + 'fr/*.fz')):
        H = fits.open(fn); a = H['SCI'].data[y0:y1, x0:].astype(float); b = H['BPM'].data[y0:y1, x0:] > 0; H.close(); d, src, sd = flat(a, b | ~np.isfinite(a)); 
        if src.mean() > .5: continue
        D.append(d.astype(np.float32)); M.append(src)
    D, M = np.array(D), np.array(M); amp = np.array([np.sqrt(max(np.var(gaussian_filter(np.where(m, 0, d), 3)), 1e-9)) for d, m in zip(D, M)])
    for _ in range(4):
        T = np.nanmedian(np.where(M, np.nan, D / amp[:, None, None]), 0); T = gaussian_filter(np.where(np.isfinite(T), T, 0), (sy, sx)); T /= T.std(); amp2 = np.array([(d * T)[~m].sum() / (T * T)[~m].sum() for d, m in zip(D, M)]); amp = np.where(amp2 > .5, amp2, np.nan); k = np.isfinite(amp); D, M, amp = D[k], M[k], amp[k]
    print('fringe frame from', len(D), 'images; amplitudes', np.round(amp, 1)); return T
if __name__ == '__main__':
    for sy, sx in ((2., 2.), (8., 1.5), (16., 1.5), (32., 1.5), (64., 1.5), (128., 1.5)): T = template(sy=sy, sx=sx); np.save(P + 'fringe_%d.npy' % sy, T.astype(np.float32))
