"""Which chips of the Legacy Surveys tables (BASS, MzLS: DR9; DECam: DR10) hold the predicted place? usage: ccds.py FILE.fits.gz"""
import sys, csv, json, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
import data, predict
from pathlib import Path
R = data.ROOT; f = sys.argv[1]; h = fits.open(f, memmap=False)[1]; d = h.data; low = {c.lower(): c for c in h.columns.names}; g = lambda k: np.asarray(d[low[k]])
mjd, ra, de, e = g('mjd_obs').astype(float), g('ra').astype(float), g('dec').astype(float), g('exptime'); out = []
for o in ('A14', 'A11'):
    P = list(csv.DictReader(open(R / f'link/work/{o}_path.csv'))); from astropy.time import Time
    m = Time([p['utc'] for p in P]).mjd; pr = np.unwrap(np.radians([float(p['ra']) for p in P])); r = np.degrees(np.interp(mjd, m, pr)); q = np.interp(mjd, m, [float(p['dec']) for p in P])
    dx = ((ra - r + 180) % 360 - 180) * np.cos(np.radians(q)); near = np.where((np.abs(dx) < .3) & (np.abs(de - q) < .3))[0]
    for i in near:
        w = WCS(naxis=2); w.wcs.crval = [d[low['crval1']][i], d[low['crval2']][i]]; w.wcs.crpix = [d[low['crpix1']][i], d[low['crpix2']][i]]; w.wcs.cd = [[d[low['cd1_1']][i], d[low['cd1_2']][i]], [d[low['cd2_1']][i], d[low['cd2_2']][i]]]; w.wcs.ctype = ['RA---TAN', 'DEC--TAN']
        x, y = w.all_world2pix([[r[i], q[i]]], 1)[0]; W, H = d[low['width']][i], d[low['height']][i]
        if -20 < x < W + 20 and -20 < y < H + 20: out.append(dict(obj=o, utc=Time(mjd[i], format='mjd').isot, ra=r[i], dec=q[i], x=float(x), y=float(y), W=int(W), H=int(H), exptime=float(e[i]), **{k: str(d[low[k]][i]).strip() for k in ('image_filename', 'image_hdu', 'camera', 'expnum', 'ccdname', 'filter', 'fwhm', 'ccdskycounts', 'ccdzpt', 'galdepth', 'ccd_cuts') if k in low}))
json.dump(out, open(f'/tmp/w/q/ccds_{Path(f).name[:22]}.json', 'w'), indent=0)
for q in out: print(q['obj'], q['utc'][:19], q['image_filename'][-45:], q['ccdname'], q['filter'], q['exptime'], 'x,y %.0f %.0f of %d %d' % (q['x'], q['y'], q['W'], q['H']), 'fwhm', q.get('fwhm', '')[:4], 'cuts', q.get('ccd_cuts'))
