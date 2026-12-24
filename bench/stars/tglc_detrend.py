"""TGLC's own light curve calibration (biweight, window 1 day, wotan; effective_psf._detrend_flux) on every pixel of its residual images.

The package divides by the median flux of the star; a residual pixel has no star, so the trend is taken off without that division.
Usage: tglc_detrend.py FIELD_DIR IN_DIR OUT_DIR [window in days]"""
import os, sys, time, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data
from wotan import flatten
F = data.Field(sys.argv[1]); I, O = map(Path, sys.argv[2:4]); O.mkdir(parents=True, exist_ok=True); w = float(sys.argv[4]) if len(sys.argv) > 4 else 1.
for f in sorted(I.glob('r_????_????.npy')):
    if (O / f.name).exists(): continue
    t0 = time.time(); R = np.load(f).astype('f8'); T = len(R); X = R.reshape(T, -1); Y = np.empty_like(X)
    for i in range(X.shape[1]):
        m = np.median(X[:, i]); sh = X[:, i] - m + 1e4; _, tr = flatten(F.t3, sh, window_length=w, method='biweight', return_trend=True); d = sh - tr; Y[:, i] = np.where(np.isfinite(d), d, 0)
    np.save(O / f.name, Y.reshape(R.shape).astype('f4')); print('detrend', f.name, f'{time.time()-t0:.0f}s', flush=True)
