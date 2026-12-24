"""Under one minute. 1: made-up stars with a made-up shape must vanish and a planted moving source must stay. 2 (with arguments FIELD_DIR GAIA_CSV RUN_DIR): a real block must equal the run with the package itself."""
import os, sys, time, numpy as np
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'): os.environ.setdefault(k, '1')
from star_model import *
r = np.random.default_rng(1); n, T = 150, 6; x, y = r.uniform(-6, n + 5, (2, 900)); m = r.uniform(9, 16, 900); q = np.arange(n); I = np.zeros((n, n))
for a, b, t in zip(x, y, m): I += 15000 * 10 ** (-.4 * (t - 10)) * np.outer(np.exp(-(q - b)**2 / 2 / .9**2), np.exp(-(q - a)**2 / 2 / .9**2)) / (2 * np.pi * .81)
mv = np.stack([np.outer(np.exp(-(q - 70)**2 / 1.6), np.exp(-(q - 60 - 3 * j)**2 / 1.6)) * 5 for j in range(T)]); X = I + 100 + r.normal(0, .3, (T, n, n)); sm = straps(1, 4, 256, n)
a, b = remove_stars(X, x, y, m, sm), remove_stars(X + mv, x, y, m, sm); s = np.s_[:, 11:139, 11:139]; left = ((b - a) * mv)[s].sum() / (mv * mv)[s].sum(); dim = I[11:139, 11:139] < 300
print(f'star light before {np.std(I[11:139, 11:139][dim]):.1f}, after {np.std(a[s][:, dim]):.2f} e/s; moving source left {left:.3f}'); assert np.std(a[s][:, dim]) < .05 * np.std(I[11:139, 11:139][dim]) and left > .9
if len(sys.argv) > 3:
    import data, pandas as pd
    fd, csv, rd = sys.argv[1:4]; Y0, X0 = map(int, sys.argv[4:6]); F = data.Field(fd); g = pd.read_csv(csv); g = g[g.phot_g_mean_mag < 25]; yr = (np.median(F.t) + 2457000 - 2451545) / 365.25 + 2000 - g.ref_epoch.values
    w = F.wcs().all_world2pix(np.c_[g.ra + np.nan_to_num(g.pmra) * yr / 3.6e6 / np.cos(np.radians(g.dec)), g.dec + np.nan_to_num(g.pmdec) * yr / 3.6e6], 0, quiet=True); X = F.bin3(F.flux('cube_fakes.npy', Y0 - 11, X0 - 11, 150, 150))[::12]
    t = time.process_time(); R = remove_stars(X, w[:, 0] - X0 + 11, w[:, 1] - Y0 + 11, tess_mag(g.phot_g_mean_mag.values, g.phot_bp_mean_mag.values, g.phot_rp_mean_mag.values), straps(F.cam, F.ccd, X0 - 11, 150))[:, 11:139, 11:139]; t = time.process_time() - t
    d = R - np.load(f'{rd}/r_{Y0:04}_{X0:04}.npy')[::12]; print(f'real block: {len(X)} bins, CPU {t:.1f} s; difference to the package: median {np.median(abs(d)):.1e}, 99.9% {np.percentile(abs(d), 99.9):.1e} e/s'); assert np.percentile(abs(d), 99.9) < .05
print('ok')
