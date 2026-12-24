"""The same weights, filter and S/N for every method. Input: residual blocks r_YYYY_XXXX.npy (3 h bins, 128 px, e/s)."""
import os, numpy as np
from scipy.ndimage import median_filter
BLK = 128


def mad(x, ax): return 1.4826 * np.nanmedian(np.abs(x - np.nanmedian(x, ax, keepdims=True)), ax)


def weights(R):
    """Residual block (T, y, x) -> clipped residual, sigma per pixel and bin. Steps and constants as in search/clean.py work(), slow mode, but from the residual alone:
    level per pixel = median over time; noise per pixel and per bin in turn; floors; less weight for pixels whose residual stays correlated for a day."""
    T = len(R); shp = R.shape[1:]; bad = ~np.isfinite(R).reshape(T, -1); X = np.where(np.isfinite(R), R, 0).reshape(T, -1).astype('f4')
    dead = bad.mean(1) > .5; X -= np.median(X[~dead], 0); s = np.ones(T, 'f4')
    for _ in range(3):
        sg = np.maximum(1.4826 * np.median(np.abs(X[~dead] / s[~dead, None]), 0), 1e-3); s = np.maximum(1.4826 * np.median(np.abs(X[:, ::3] / sg[::3]), 1), 1e-3); s /= np.median(s[~dead]); s = np.maximum(s, .6)
    if os.environ.get('WEIGHTS') == 'plain':      # check: plain inverse variance, no clipping, no floors, no rule for slow pixels
        s[dead] = 1e3; sd = np.maximum(1.4826 * np.median(np.abs(X[~dead]), 0), 1e-3) * s[:, None]; iv = 1 / sd**2; iv[bad] = 0; return (X * iv).reshape(T, *shp).astype('f4'), iv.reshape(T, *shp).astype('f4'), X.reshape(T, *shp)
    s[dead] = 1e3; sg = np.maximum(sg, .6 * np.percentile(sg, 20)); r = np.clip(X / (sg * s[:, None]), -5, 5); r[bad] = 0
    red = 8; G = T // red; q = r[:G * red].reshape(G, red, -1).mean(1); rho = np.maximum(1, red * np.median(q * q, 0) / .455 / np.maximum(np.median(r * r, 0) / .455, .05) / 1.6)
    sd = sg * s[:, None] * np.sqrt(rho); iv = 1 / sd**2; iv[bad] = 0; n = r / np.sqrt(rho) / sd; n[bad] = 0
    return n.reshape(T, *shp).astype('f4'), iv.reshape(T, *shp).astype('f4'), X.reshape(T, *shp)


def fcorr(A, K):
    """Correlation of every image with the 7 x 7 kernel, edges filled with zero."""
    h = K.shape[0] // 2; O = np.zeros_like(A); P = np.pad(A, ((0, 0), (h, h), (h, h)))
    H, W = A.shape[1:]
    for i in range(2 * h + 1):
        for j in range(2 * h + 1): O += K[i, j] * P[:, i:i + H, j:j + W]
    return O


def sample(A, x, y):
    """Bilinear values at (time, y, x); x, y (n, T); 0 outside."""
    T, H, W = A.shape; i, j = np.floor(y).astype(int), np.floor(x).astype(int); ok = (i >= 0) & (j >= 0) & (i < H - 1) & (j < W - 1); i, j = np.where(ok, i, 0), np.where(ok, j, 0); f, g = y - i, x - j; k = np.arange(T)[None]
    return np.where(ok, (1 - f) * ((1 - g) * A[k, i, j] + g * A[k, i, j + 1]) + f * ((1 - g) * A[k, i + 1, j] + g * A[k, i + 1, j + 1]), 0)
