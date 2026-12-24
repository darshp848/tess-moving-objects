"""TGLC 0.8.1 (Te Han et al., MIT) on our binned images: effective PSF of all Gaia DR3 stars, fitted per image.

Parts of source() follow the package closely (MIT License, Copyright (c) 2022 Te Han).
The model is the package's own full-frame path: ffi.Source -> effective_psf.get_psf -> fit_psf (defaults of target_lightcurve.epsf).
Usage: run_tglc.py [--check N] FIELD_DIR GAIA_CSV OUT_PREFIX fakes,nofakes y0 x0 [y0 x0 ...]
"""
import os, sys, time
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(k, '1')
import numpy as np, warnings
from pathlib import Path
from astropy.io import fits
from astropy.table import Table
from scipy.linalg import solve_triangular
sys.path.insert(0, str(Path(__file__).parent))
import data
from tglc import ffi, effective_psf as ep
from tglc.astrometry import propagate_catalog_positions, in_model_catalog, persistent_bad_pixels
import importlib_resources
SIZE = 150      # the package's full-frame default
PSF, FACTOR, EDGE, POWER, SAT, DIL = 11, 2, 1e-4, 1.4, 80000., 1       # defaults of target_lightcurve.epsf


def catalog(csv, time):
    """Gaia table as Source.search_gaia returns it, moved to the epoch of the images by the package's own function."""
    import pandas as pd
    q = pd.read_csv(csv); t = Table()
    t['DESIGNATION'] = np.array([f'Gaia DR3 {i}' for i in q.source_id]); t['phot_g_mean_mag'] = q.phot_g_mean_mag.values; t['phot_bp_mean_mag'] = q.phot_bp_mean_mag.values; t['phot_rp_mean_mag'] = q.phot_rp_mean_mag.values
    for k in ('ra', 'dec', 'pmra', 'pmdec', 'ref_epoch'): t[k] = q[k].values
    return propagate_catalog_positions(t, time)


def source(F, cat, xy, flux, t, x0, y0):
    """An ffi.Source without its network calls; same columns, colour formula, cuts and order as Source.__init__."""
    s = ffi.Source.__new__(ffi.Source); s.size, s.sector, s.camera, s.ccd = SIZE, F.sec, F.cam, F.ccd; s.flux, s.time = flux, np.array(t); s.transient = None; s.ffi = 'SPOC'
    s.quality = np.zeros(len(t), int); s.cadence = np.arange(len(t)); s.wcs = F.wcs()
    m = fits.open(importlib_resources.files('tglc').joinpath('background_mask/median_mask.fits').open('rb'))[0].data[(F.cam - 1) * 4 + F.ccd - 1, :]
    m = np.repeat(m.reshape(1, 2048), 2048, axis=0)[y0:y0 + SIZE, x0:x0 + SIZE]; s.mask = np.ma.masked_equal(np.ma.masked_array(m, mask=persistent_bad_pixels(flux) | ~np.isfinite(m)), 0)
    x, y = xy[0] - x0, xy[1] - y0; G = np.asarray(cat['phot_g_mean_mag'], float); d = np.asarray(cat['phot_bp_mean_mag'], float) - np.asarray(cat['phot_rp_mean_mag'], float)
    T = G - 0.00522555 * d**3 + 0.0891337 * d**2 - 0.633923 * d + 0.0324473; T = np.where(np.isnan(T), G - .430, T)
    ok = in_model_catalog(x, y, flux.shape[1:]) & np.isfinite(T) & (G < 25); g = cat[ok]; T = T[ok]; f = 10 ** (-T / 2.5)
    g['tess_mag'] = T; g['tess_flux'] = f; g['tess_flux_ratio'] = f / f.max(); g[f'sector_{s.sector}_x'] = x[ok]; g[f'sector_{s.sector}_y'] = y[ok]; g.sort('tess_mag'); s.gaia = g
    return s


def equations(A, W, rows=None):
    """A^T W A (lower half) in slices that fit the cache. W: squared weights, may be signed ( when it is a difference)."""
    from scipy.linalg import blas
    N = np.zeros((A.shape[1],) * 2, order="F"); rows = np.flatnonzero(W) if rows is None else rows
    for sg in (1, -1):
        k = rows[W[rows] * sg > 0]
        for q in np.array_split(k, max(1, len(k) // 700)):
            if len(q): N = blas.dsyrk(float(sg), A[q] * np.sqrt(W[q] * sg)[:, None], beta=1., c=N, trans=1, lower=1, overwrite_c=1)
    return N


def fit_fast(A, s, over, j, keep=None):
    """fit_psf with the same equations, pixels and weights, solved by normal equations with column scaling and refinement (checked against the package's solver, --check).
    keep: dict that holds the matrix of the same bin of the other cube; only pixels whose weight differs are then added."""
    bad = ep._source_pixel_mask(s, j, SAT, DIL).flatten(); f = s.flux[j].flatten().astype('f8'); use = ~bad
    if not use.any(): return np.full(A.shape[1], np.nan)
    bad |= f < .8 * np.median(f[use]); n = s.size**2; W = np.zeros(n); W[~bad] = np.abs(f[~bad]) ** (-2 * POWER)
    if keep is not None and j in keep: N0, W0 = keep.pop(j); d = np.flatnonzero(W != W0); N = N0 + equations(A[:n], W - W0, d)
    else:
        N = equations(A[:n], W)
        if keep is not None: keep[j] = N, W
    e = A[n:].diagonal(); M = N.copy(); M[np.arange(len(e)), np.arange(len(e))] += e * e          # the package's edge term is diagonal
    from scipy.linalg import cho_factor, cho_solve
    c = np.sqrt(M.diagonal()); M /= c[:, None]; M /= c
    try: C = cho_factor(M, lower=True, check_finite=False, overwrite_a=True)
    except np.linalg.LinAlgError: return ep.fit_psf(A, s, over, power=POWER, time=j, saturation_limit=SAT, saturation_dilation=DIL)
    z = np.zeros(len(c)); E = np.r_[e, np.zeros(len(c) - len(e))]
    for _ in range(3): g = z / c; z += cho_solve(C, (A[:n].T @ (W * (f - A[:n] @ g)) - E * E * g) / c)
    return z / c


def tile(F, cat, xy, cubes, y0, x0, check=0):
    """Residuals of the 128 px block at (y0, x0) for each cube, 3 h bins, e/s."""
    m = (SIZE - data.BLK) // 2; a, b = min(max(y0 - m, 0), 2048 - SIZE), min(max(x0 - m, 0), 2048 - SIZE); n = SIZE**2; out = []; S = []
    for c in cubes: S.append(source(F, cat, xy, F.bin3(F.flux(c, a, b, SIZE, SIZE)), F.t3, b, a))
    A, info, over, _, _ = ep.get_psf(S[0], factor=FACTOR, psf_size=PSF, edge_compression=EDGE); out = [np.empty_like(s.flux) for s in S]
    for j in range(len(F.t3)):
        keep = {} if len(cubes) > 1 else None
        for i, s in enumerate(S):
            t1 = time.time(); e1 = fit_fast(A, s, over, j, keep); t2 = time.time()
            if j < check:
                e0 = ep.fit_psf(A, s, over, power=POWER, time=j, saturation_limit=SAT, saturation_dilation=DIL); d = A[:n] @ (e1 - e0); print(f'check bin {j} cube {cubes[i]}: own solver {time.time()-t2:.2f}s ours {t2-t1:.2f}s model difference rms {d.std():.2e} max {abs(d).max():.2e} e/s', flush=True)
            out[i][j] = s.flux[j] - (A[:n] @ e1).reshape(SIZE, SIZE)
    return [R[:, y0 - a:y0 - a + data.BLK, x0 - b:x0 - b + data.BLK].astype('f4') for R in out], len(S[0].gaia)


if __name__ == '__main__':
    a = sys.argv[1:]; chk = 0
    if a[0] == '--check': chk = int(a[1]); a = a[2:]
    F = data.Field(a[0]); root = a[2]; names = a[3].split(','); cat = catalog(a[1], F.t); w = F.wcs(); xy = w.all_world2pix(np.c_[cat['ra_epoch'], cat['dec_epoch']], 0, quiet=True).T
    for y0, x0 in np.array(a[4:], int).reshape(-1, 2):
        todo = [(c, Path(f'{root}_{c}') / f'r_{y0:04}_{x0:04}.npy') for c in names]; todo = [q for q in todo if not q[1].exists()]
        if not todo: continue
        t0 = time.time(); R, ns = tile(F, cat, xy, [f'cube_{c}.npy' for c, _ in todo], y0, x0, chk); chk = 0
        for (c, f), r in zip(todo, R): f.parent.mkdir(parents=True, exist_ok=True); np.save(f, r)
        print(f'tglc block {y0} {x0} {[c for c, _ in todo]} stars {ns} {time.time()-t0:.0f}s failed bins {[int(np.isnan(r).any((1, 2)).sum()) for r in R]}', flush=True)
