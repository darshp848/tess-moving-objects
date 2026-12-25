"""Single chips of BASS / MzLS from the public viewer (image and mask) as a FITS file that cfht_look.py reads. north_get.py DIR CHIP ..."""
import sys, os, gzip, io, numpy as np, decam; from astropy.io import fits
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
for c in sys.argv[2:]:
    X = []
    for k in ('image', 'dq'):
        try: b = decam.get(f'{decam.LV}{k}-data/ls-dr9-north/{c}', tries=3); X.append(fits.open(io.BytesIO(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b), memmap=False))
        except Exception as e: print(c, k, repr(e)[:100]); X.append(None)
    if X[0] is None: continue
    h = X[0][-1]; a = h.data.astype(np.float32); q = X[1][-1].data if X[1] else np.zeros(a.shape); u, n = np.unique(q, return_counts=True); a = np.where(q > 0, np.nan, a); P = X[0][0].header; print(c, a.shape, 'mask', dict(zip(u.tolist()[:8], n.tolist()[:8])), {k: P.get(k, h.header.get(k)) for k in ('MJD-OBS', 'MJD_OBS', 'DATE-OBS', 'UT', 'EXPTIME', 'FILTER', 'OBJECT')}, 'median', np.nanmedian(a), flush=True); H = h.header.copy(); H['EXTNAME'] = c.split('-')[-1]; fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(a, H, name=c.split('-')[-1])]).writeto(f'{D}/{c}.fits', overwrite=True)
