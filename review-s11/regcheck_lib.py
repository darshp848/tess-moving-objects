import io, numpy as np, requests, decam as dc
from astropy.io import fits; from astropy.wcs import WCS
from scipy.signal import fftconvolve
from scipy.ndimage import map_coordinates, gaussian_filter
UA = {"User-Agent": "research-script/1.0"}
def coadd_on_grid(ra0, de0, band, half=250):
    q = requests.get('https://www.legacysurvey.org/viewer/cutout.fits', params=dict(ra=round(ra0, 6), dec=round(de0, 6), layer='ls-dr10', pixscale=0.262, bands=band, size=2 * half), headers=UA, timeout=120)
    hd = fits.open(io.BytesIO(q.content))[0]; im = hd.data; im = im[0] if im.ndim == 3 else im; w = WCS(hd.header).celestial
    c0 = dc.N // 2; yy, xx = np.mgrid[c0 - half:c0 + half, c0 - half:c0 + half]
    ra, de = dc.sky(-(xx - c0) * dc.PIX, (yy - c0) * dc.PIX, ra0, de0); px, py = w.all_world2pix(ra, de, 0)
    return map_coordinates(im.astype('f8'), [py, px], order=1, cval=0.0)
def off(a, b, hw=30):
    A = np.clip(gaussian_filter(a, 1.5), 0, np.percentile(a, 99.9)); B = np.clip(gaussian_filter(b, 1.5), 0, np.percentile(b, 99.9)); n = A.shape[0] // 2
    cc = fftconvolve(A - A.mean(), (B - B.mean())[::-1, ::-1], mode='same'); k = cc[n - hw:n + hw + 1, n - hw:n + hw + 1]; j = np.unravel_index(np.argmax(k), k.shape); return (j[1] - hw) * dc.PIX, (j[0] - hw) * dc.PIX, float(k.max() / (A.std() * B.std() * A.size))
