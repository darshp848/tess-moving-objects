"""Input shared by all methods: a 1 h binned cube (ours, minus a mid-sector frame `ref` and a smooth sky) plus `ref`."""
import json, numpy as np
from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS

BLK = 128


class Field:
    def __init__(s, d):
        s.d = Path(d); s.meta = json.load(open(s.d / 'meta.json')); b = s.meta['bins']
        s.t = np.array([q['btjd'] for q in b]); s.bg = np.array([q['bg'] for q in b]); s.n = np.array([q['n'] for q in b])
        s.sec, s.cam, s.ccd = s.meta['sector'], s.meta['cam'], s.meta['ccd']; s.hdr = fits.Header.fromstring(s.meta['wcs'], sep='\n')
        s.ref = np.load(s.d / 'ref.npy', mmap_mode='r'); c = json.load(open(s.d / 'region.json')); s.region = c; s.cx, s.cy = c['cut']['x0'], c['cut']['y0']
        g = np.floor((s.t - s.t[0]) * 24 / 3 + .02).astype(int); s.g3 = [np.where(g == k)[0] for k in np.unique(g)]      # same rule as search/clean.py groups()
        s.t3 = np.array([s.t[k].mean() for k in s.g3])

    def flux(s, src, y0, x0, ny, nx, ref=True):
        """Star images again: binned differences plus the reference frame, e/s, bins at 1 h."""
        c = np.load(s.d / src, mmap_mode='r'); assert len(c) == len(s.t); r, k = y0 - s.cy, x0 - s.cx; assert r >= 0 and k >= 0 and r + ny <= c.shape[1] and k + nx <= c.shape[2]
        return c[:, r:r + ny, k:k + nx].astype('f4') + (np.asarray(s.ref[r:r + ny, k:k + nx], 'f4') if ref else 0)

    def bin3(s, A): return np.stack([A[k].mean(0) for k in s.g3])

    def wcs(s, y0=0, x0=0):
        """WCS for 0-based pixels of a cut that starts at trimmed pixel (x0, y0); SIP centre moved as well."""
        h = s.hdr.copy(); h['CRPIX1'] -= 44 + x0; h['CRPIX2'] -= y0; w = WCS(h).celestial
        return w
