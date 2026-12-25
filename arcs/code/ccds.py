"""Chips of the Legacy Surveys tables (DR11/DR10: DECam, Bok, Mosaic3) that hold the predicted place of an object at the time of the exposure. usage: ccds.py FILE OBJ ..."""
import sys, csv, json, numpy as np, pred
from pathlib import Path; from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
f = sys.argv[1]; h = fits.open(f, memmap=True)[1]; d = h.data; low = {c.lower(): c for c in h.columns.names}; g = lambda k: np.asarray(d[low[k]]); mjd, ra, de = [g(k).astype(float) for k in ('mjd_obs', 'ra', 'dec')]; out = []; print(Path(f).name, len(d), 'chips', Time([mjd.min(), mjd.max()], format='mjd').iso, flush=True)
for o in sys.argv[2:]:
    P = list(csv.DictReader(open(pred.R / f'work/{o}_path.csv'))); m = Time([p['utc'] for p in P]).mjd; pr = np.unwrap(np.radians([float(p['ra']) for p in P])); r = np.degrees(np.interp(mjd, m, pr)); q = np.interp(mjd, m, [float(p['dec']) for p in P]); dm = np.interp(mjd, m, [float(p['dmag']) for p in P])
    near = np.where((abs(((ra - r + 180) % 360 - 180) * np.cos(np.radians(q))) < .25) & (abs(de - q) < .25))[0]
    for i in near:
        w = WCS(naxis=2); G = lambda k: float(d[low[k]][i]); w.wcs.crval = [G('crval1'), G('crval2')]; w.wcs.crpix = [G('crpix1'), G('crpix2')]; w.wcs.cd = [[G('cd1_1'), G('cd1_2')], [G('cd2_1'), G('cd2_2')]]; w.wcs.ctype = ['RA---TAN', 'DEC--TAN']; x, y = w.all_world2pix([[r[i], q[i]]], 1)[0]; W, H = G('width'), G('height')
        if -10 < x < W + 10 and -10 < y < H + 10: out.append(dict(obj=o, utc=Time(mjd[i], format='mjd').isot[:19], mjd=float(mjd[i]), ra=float(r[i]), dec=float(q[i]), dmag=float(dm[i]), x=float(x), y=float(y), W=W, H=H, **{k: (lambda v: v.strip() if isinstance(v, str) else float(v))(d[low[k]][i]) for k in ('image_filename', 'image_hdu', 'camera', 'expnum', 'ccdname', 'filter', 'fwhm', 'exptime', 'ccdzpt', 'galdepth', 'psfdepth', 'ccd_cuts') if k in low}))
json.dump(out, open(f'/tmp/w/q/ccds_{Path(f).name[:-8]}.json', 'w'), indent=0)
