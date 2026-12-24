"""Stars off one block of the binned cube, before our own cleaning: the star model of TGLC with only numpy and scipy.

Method, equations, constants and the strap map (tglc_straps.npy) come from TGLC 0.8.1, tglc/effective_psf.py, target_lightcurve.py, ffi.py and
background_mask/: Te Han and Timothy D. Brandt 2023, AJ 165, 71. https://github.com/TeHanHunter/TESS_Gaia_Light_Curve
    MIT License. Copyright (c) 2022 Te Han
    Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
    The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
    THE SOFTWARE.
Changes here: the matrix is built for all stars at once, and the least squares are solved by normal equations.

Use in the search (see README.md: an extra test, not in the rules):
    r = remove_stars(X, x, y, tmag, straps(cam, ccd, x0, 150))       # X: 3 h means of cube + ref, (bins, 150, 150), the block with 11 px margin
    then search/clean.py `block` on r[:, 11:139, 11:139]
"""
import os, sys, numpy as np
from pathlib import Path
from scipy.linalg import blas, cho_factor, cho_solve
from scipy.ndimage import binary_dilation
PSF, FAC, EDGE, POWER, SAT, HALO = 11, 2, 1e-4, 1.4, 8e4, 6.; OV = PSF * FAC + 1


def tess_mag(g, bp, rp):
    """TGLC's colour formula; stars without colour: G - 0.43."""
    d = bp - rp; t = g - .00522555 * d**3 + .0891337 * d**2 - .633923 * d + .0324473; return np.where(np.isfinite(t), t, g - .43)


def straps(cam, ccd, x0, n):
    """Strap map of the chip for the columns x0 .. x0 + n (trimmed, from 0)."""
    m = np.load(Path(__file__).with_name('tglc_straps.npy'))[(cam - 1) * 4 + ccd - 1, x0:x0 + n]; return np.where(np.isfinite(m), m, 0)


def matrix(n, x, y, f, strap):
    """Pixels x (star shape samples + 6 background terms). x, y: star places in the cut, pixel centres at whole numbers."""
    H = PSF // 2; A = np.zeros(n * n * (OV * OV + 6)); K = OV * OV + 6; o = np.arange(-H, H + 1)
    def axis(p): r = np.rint(p).astype(int); c = (r - H - p) * FAC + OV // 2; k = np.floor(c).astype(int); k -= (k + FAC * (PSF - 1) == OV - 1); return r, k, c - k
    for q in np.array_split(np.arange(len(x)), max(1, len(x) // 3000)):
        rx, kx, dx = axis(x[q]); ry, ky, dy = axis(y[q]); px = rx[:, None, None] + o; py = ry[:, None, None] + o[:, None]; ok = (px >= 0) & (px < n) & (py >= 0) & (py < n)
        node = (kx[:, None, None] + FAC * (o + H)) + OV * (ky[:, None, None] + FAC * (o[:, None] + H)); b = ((py * n + px) * K + node)[ok]; s = np.broadcast_to(np.arange(len(q))[:, None, None], ok.shape)[ok]
        for a, w in ((0, (1 - dx) * (1 - dy)), (1, dx * (1 - dy)), (OV, (1 - dx) * dy), (OV + 1, dx * dy)): A += np.bincount(b + a, (w * f[q])[s], len(A))
    A = A.reshape(n * n, K); yy, xx = np.mgrid[:n, :n] - (n - 1) / 2; m = np.broadcast_to(strap, (n, n)); A[:, -6:] = np.stack([m * yy, m * xx, m, xx, yy, np.ones((n, n))], -1).reshape(-1, 6)
    return A


def remove_stars(X, x, y, tmag, strap):
    """X (bins, n, n) in e/s with the star light in it; x, y, tmag of all Gaia stars in the cut and 6 px around it. Returns X minus stars and background."""
    T, n, _ = X.shape; X = np.asarray(X); k = np.isfinite(tmag) & (x >= -HALO) & (x <= n - 1 + HALO) & (y >= -HALO) & (y <= n - 1 + HALO); f = 10 ** (-.4 * (tmag[k] - tmag[k].min())); A = matrix(n, np.asarray(x)[k], np.asarray(y)[k], f, strap)
    c = np.arange(OV) - OV // 2; e = np.r_[((1 - np.exp(-.5 * (c[None]**4 + c[:, None]**4) / PSF**4)) * EDGE).ravel(), np.zeros(6)]; never = np.broadcast_to(strap == 0, (n, n)) | ~np.isfinite(X).any(0); R = np.full(X.shape, np.nan, 'f4')
    for j in range(T):
        bad = never | ~np.isfinite(X[j]) | (X[j] == 0) | binary_dilation(np.isfinite(X[j]) & (X[j] >= SAT))
        if bad.all(): continue
        bad |= X[j] < .8 * np.median(X[j][~bad]); b = bad.ravel(); v = np.where(b, 0, X[j].ravel()).astype('f8'); W = np.zeros(n * n); W[~b] = np.abs(v[~b]) ** (-2 * POWER); N = np.zeros((A.shape[1],) * 2, order='F')
        for q in np.array_split(np.flatnonzero(W), 30): N = blas.dsyrk(1., A[q] * np.sqrt(W[q])[:, None], beta=1., c=N, trans=1, lower=1, overwrite_c=1)
        N[np.diag_indices(len(N))] += e * e; s = np.sqrt(np.maximum(N.diagonal(), 1e-300)); N /= s[:, None]; N /= s
        try: C = cho_factor(N, lower=True, check_finite=False, overwrite_a=True)
        except np.linalg.LinAlgError: continue          # this bin stays empty (nan)
        p = np.zeros(len(s))
        for _ in range(3): p += cho_solve(C, (A.T @ (W * (v - A @ (p / s))) - e * e * p / s) / s) / 1.
        R[j] = X[j] - (A @ (p / s)).reshape(n, n)
    return R
