"""Step 5: DECam frames at my predicted place. Uses Legacy Survey DR10 cutout tiles (ooi image, oow weight, ood DQ, ccds table)."""
import glob, json, numpy as np, warnings, sys, os
from astropy.io import fits; from astropy.wcs import WCS; from astropy.table import Table
from scipy.ndimage import gaussian_filter, median_filter, binary_dilation, zoom
warnings.filterwarnings('ignore')
DD = '/home/user/s11data/decam/'
pred = json.load(open('decam_pred.json'))
RA0, DE0 = pred['ra'][4], pred['dec'][4]; MJD0 = pred['mjd'][4]
rate = np.array(pred['rate_arcsec_h']); ax = np.array(pred['axis']); ax = ax / np.linalg.norm(ax); axp = np.array([-ax[1], ax[0]])
PIX = 0.262  # arcsec, common grid (DECam native scale)
HALF = 200.0  # arcsec half-size of the common grid
N = int(2 * HALF / PIX) + 1
gy, gx = np.mgrid[0:N, 0:N]; XI = -(gx - N // 2) * PIX; ETA = (gy - N // 2) * PIX  # xi = dRA*cos (east positive to the left), eta = dDec, arcsec
def sky(xi, eta, ra0=RA0, de0=DE0): return ra0 + xi / 3600 / np.cos(np.radians(de0)), de0 + eta / 3600
def tiles():
    out = [d for d in sorted(glob.glob(DD + 's1600/*/')) + sorted(glob.glob(DD + 't_*/*/'))]
    return out
def load_exposure(expnum, ccd, shift=(0, 0), ra0=RA0, de0=DE0, dirs=None):
    """mosaic of all tiles for one exposure onto the common grid (nearest tile pixel, bilinear). shift: arcsec offset of the grid centre (object motion). returns img (nanomaggies/px of the grid... kept in image counts), ivar, zpt info."""
    img = np.full((N, N), np.nan, 'f4'); wt = np.zeros((N, N), 'f4'); meta = None
    ra, de = sky(XI + shift[0], ETA + shift[1], ra0, de0)
    for d in (tiles() if dirs is None else dirs):
        f = d + f'images/decam-{expnum:08d}-{ccd}-sub_ooi_.fits'
        if not os.path.exists(f): continue
        h = fits.open(f); im = h[1].data.astype('f4'); hd = h[1].header; w = WCS(hd)
        ww = fits.open(f.replace('_ooi_', '_oow_'))[1].data.astype('f4'); dq = fits.open(f.replace('_ooi_', '_ood_'))[1].data
        ww = np.where(dq == 0, ww, 0)
        # pixel coordinates on a coarse 40 x 40 grid, then bilinear interpolation (the WCS is smooth over 400 arcsec)
        ci = np.linspace(0, N - 1, 40); cy, cx = np.meshgrid(ci, ci, indexing='ij')
        cra, cde = sky(-(cx - N // 2) * PIX + shift[0], (cy - N // 2) * PIX + shift[1], ra0, de0)
        px, py = w.all_world2pix(cra, cde, 0)
        from scipy.ndimage import map_coordinates
        coords = np.array([gy * (39 / (N - 1)), gx * (39 / (N - 1))])
        x = map_coordinates(px, coords, order=1); y = map_coordinates(py, coords, order=1)
        xi = np.round(x).astype(int); yi = np.round(y).astype(int)
        ok = (xi >= 0) & (xi < im.shape[1]) & (yi >= 0) & (yi < im.shape[0]) & ~np.isfinite(img)
        img[ok] = im[yi[ok], xi[ok]]; wt[ok] = ww[yi[ok], xi[ok]]
        if meta is None:
            t = Table.read(glob.glob(d + 'survey-ccds*')[0]); r = t[(t['expnum'] == expnum) & (np.char.strip(t['ccdname']) == ccd)][0]
            meta = dict(expnum=int(expnum), ccd=ccd, filter=str(r['filter']).strip(), mjd=float(r['mjd_obs']), exptime=float(r['exptime']), fwhm=float(r['fwhm']) * 0.262, zpt=float(r['ccdzpt']), sig1=float(r['sig1']))
    return img, wt, meta
def prep(img, wt, meta, cell_arcsec=60):
    """sky-subtract (median in cells), scale to flux units where mag = 22.5 - 2.5 log10(f) per DECam pixel area kept (counts/s -> nanomaggies)."""
    good = np.isfinite(img) & (wt > 0)
    scale = 10 ** (-0.4 * (meta['zpt'] - 22.5)) / meta['exptime']  # counts -> nanomaggies
    f = np.where(good, img, np.nan) * scale
    c = int(cell_arcsec / PIX); ny = N // c
    med = np.nanmedian(f[:ny * c, :ny * c].reshape(ny, c, ny, c), axis=(1, 3)); med = np.where(np.isfinite(med), med, np.nanmedian(med))
    bg = zoom(med, (N / ny, N / ny), order=1)[:N, :N]
    f = f - bg
    var = np.where(good, 1 / np.maximum(wt, 1e-12), np.inf) * scale ** 2
    return np.where(good, f, 0), var, good
def mf(f, var, good, sig_arcsec):
    """matched filter with Gaussian of sigma (arcsec) -> flux estimate and its variance (total flux of a source of that shape)."""
    s = sig_arcsec / PIX; iv = np.where(good, 1 / var, 0)
    num = gaussian_filter(f * iv, s, mode='constant'); den = gaussian_filter(iv, s / np.sqrt(2), mode='constant') / (4 * np.pi * s ** 2)
    return num, den
