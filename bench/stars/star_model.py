"""TGLC's star model as a step before our cleaning, in a form the search can call. Needs tglc 0.8.1 (MIT, Copyright (c) 2022 Te Han) in the environment.

    model = StarModel(field_dir, gaia_csv)
    residual, weight = model(y0, x0, 'cube_nofakes.npy', clean_block)      # 3 h bins, 128 x 128 px, e/s and 1/(e/s)^2

clean_block(X, t, cfg, noise) is search/clean.py `block`; cfg its slow setting; None leaves it out. Extra test in README.md, not a drop-in decision."""
import numpy as np
import data, run_tglc
from common import weights


class StarModel:
    def __init__(s, field_dir, gaia_csv):
        s.F = data.Field(field_dir); s.cat = run_tglc.catalog(gaia_csv, s.F.t); s.xy = s.F.wcs().all_world2pix(np.c_[s.cat['ra_epoch'], s.cat['dec_epoch']], 0, quiet=True).T
        tn = np.array([b['noise'] for b in s.F.meta['bins']]); s.nz = np.array([np.sqrt((tn[g]**2).sum()) / len(g) for g in s.F.g3])

    def __call__(s, y0, x0, cube, clean_block=None, cfg=None):
        R = np.nan_to_num(run_tglc.tile(s.F, s.cat, s.xy, [cube], y0, x0)[0][0])
        if clean_block is not None: R = clean_block(R.reshape(len(R), -1), s.F.t3, cfg, s.nz)[0].reshape(R.shape)
        n, iv, _ = weights(R); return np.where(iv > 0, n / np.maximum(iv, 1e-12), 0), iv
