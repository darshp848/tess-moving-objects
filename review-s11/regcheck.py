"""Absolute registration of my DECam target frames against the DR10 deep coadd (viewer cutout)."""
import json, io, glob, numpy as np, requests, decam as dc
from astropy.io import fits; from astropy.wcs import WCS
from scipy.signal import fftconvolve
from scipy.ndimage import map_coordinates, gaussian_filter
UA = {'User-Agent': 'research-script/1.0'}
def coadd_on_grid(ra0, de0, band, half=250):
    q = requests.get('https://www.legacysurvey.org/viewer/cutout.fits', params=dict(ra=round(ra0, 6), dec=round(de0, 6), layer='ls-dr10', pixscale=0.262, bands=band, size=2 * half), headers=UA, timeout=120)
    hd = fits.open(io.BytesIO(q.content))[0]; im = hd.data; im = im[0] if im.ndim == 3 else im; w = WCS(hd.header).celestial
    c0 = dc.N // 2; yy, xx = np.mgrid[c0 - half:c0 + half, c0 - half:c0 + half]
    ra, de = dc.sky(-(xx - c0) * dc.PIX, (yy - c0) * dc.PIX, ra0, de0); px, py = w.all_world2pix(ra, de, 0)
    return map_coordinates(im.astype('f8'), [py, px], order=1, cval=0.0)
def off(a, b, hw=30):
    A = np.clip(gaussian_filter(a, 1.5), 0, np.percentile(a, 99.9)); B = np.clip(gaussian_filter(b, 1.5), 0, np.percentile(b, 99.9)); n = A.shape[0] // 2
    cc = fftconvolve(A - A.mean(), (B - B.mean())[::-1, ::-1], mode='same'); k = cc[n - hw:n + hw + 1, n - hw:n + hw + 1]; j = np.unravel_index(np.argmax(k), k.shape); return (j[1] - hw) * dc.PIX, (j[0] - hw) * dc.PIX, float(k.max() / (A.std() * B.std() * A.size))
ps = {h['expnum']: h for h in json.load(open('othernights_pred.json'))}
jobs = [('main 750149 r', 750149, 'N25', dc.RA0, dc.DE0, None, 'r'), ('main 750142 z', 750142, 'N25', dc.RA0, dc.DE0, None, 'z'), ('main 750151 g', 750151, 'N25', dc.RA0, dc.DE0, None, 'g')]
for e, cb in ((823604, 'g'), (970419, 'r'), (1019889, 'g')):
    h = ps[e]; jobs.append((f'night {e} {h["band"]} vs coadd {cb}', e, h['ccd'], h['two']['ra'], h['two']['dec'], glob.glob(dc.DD + f'n_night_{e}/*/'), cb))
out = {}
for name, e, c, ra0, de0, dirs, cb in jobs:
    img, wt, meta = dc.load_exposure(e, c, ra0=ra0, de0=de0, dirs=dirs); f, var, good = dc.prep(img, wt, meta)
    c0 = dc.N // 2; a = f[c0 - 250:c0 + 250, c0 - 250:c0 + 250]; b = coadd_on_grid(ra0, de0, cb)
    dx, dy, cc = off(a, b); out[name] = [dx, dy, cc]
    print(name, 'frame minus coadd offset arcsec: grid x %.2f (east is -x), y(dec) %.2f, correlation %.2f' % (dx, dy, cc), flush=True)
json.dump(out, open('regcheck.json', 'w'), indent=1)
