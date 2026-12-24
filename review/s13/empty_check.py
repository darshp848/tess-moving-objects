"""Is the sky place where the object was measured empty in images from other nights?
For each measured position: list exposures there (Legacy Surveys viewer), take up to NMAX other-night CCDs
(longest r/i/z first, then g), and do forced fixed-width Gaussian photometry at the measured RA, Dec
(header WCS shifted by its median offset from Gaia-free detections is not attempted: the header WCS is used as is,
good to about 0.2 arcsec, so the forced aperture is the PSF and a 1.5 arcsec peak search is also reported)."""
import sys, os, re, json, glob, numpy as np, warnings
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # copy of review/peak3/empty_check.py, paths and keys changed
import fetch
OUT = '/home/user/work-r/s13/out/'; NMAX = 3

def listing(ra, de, layer):
    t = fetch.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=layer)).text
    rows = re.findall(r'/viewer/ccd/' + layer + r'/decam-(\d+)-(\w+)\.xhtml[^>]*>decam (\w) [^<]*</a>,\s*([\d.]+) sec.*?(c4d_\d{6}_\d{6})', t, re.S)
    return sorted(set(rows))

def forced(expnum, ccd, layer, ra, de):
    f = fetch.ccd_file(expnum, ccd, layer)
    try:
        h = fits.open(f); P = h[0].header; E = h[-1].header; d = h[-1].data.astype(float); w = WCS(E)
        x, y = map(float, w.all_world2pix(ra, de, 0)); sig = float(E.get('FWHM', 4.5)) / 2.355; hb = 40
        xi, yi = int(round(x)), int(round(y))
        if yi - hb < 0 or xi - hb < 0 or yi + hb + 1 > d.shape[0] or xi + hb + 1 > d.shape[1]: return dict(expnum=expnum, ccd=ccd, note='too near the CCD edge')
        s = d[yi - hb:yi + hb + 1, xi - hb:xi + hb + 1]; s = s - np.nanmedian(s); s = np.where(np.isfinite(s), s, 0)
        yy, xx = np.mgrid[yi - hb:yi + hb + 1, xi - hb:xi + hb + 1]; rr = np.hypot(xx - x, yy - y)
        rms = 1.48 * np.median(abs(s)); Pm = np.exp(-rr ** 2 / (2 * sig * sig)); m = rr < 3.5 * sig
        bkg = np.median(s[(rr > 5 * sig) & (rr < 9 * sig)])
        amp = (Pm[m] * (s[m] - bkg)).sum() / (Pm[m] ** 2).sum(); sn = amp * np.sqrt((Pm[m] ** 2).sum()) / rms
        sm = gaussian_filter(s, sig); nsm = 1.48 * np.median(abs(sm - np.median(sm))); snm = (sm - np.median(sm)) / nsm
        near = rr < 1.5 / 0.2626
        zp = P.get('MAGZERO'); lim = None
        if zp: lim = float(zp - 2.5 * np.log10(5 * rms / np.sqrt((Pm[m] ** 2).sum()) * 2 * np.pi * sig * sig))
        return dict(expnum=int(expnum), ccd=ccd, filter=P['FILTER'][:1], date_obs=P['DATE-OBS'], exptime=float(P['EXPTIME']), fwhm_arcsec=sig * 2.355 * 0.2626,
                    forced_sn=float(sn), max_smoothed_sn_within_1p5arcsec=float(snm[near].max()), approx_5sigma_limit_mag=lim, edge_px=float(min(x, y, d.shape[1] - x, d.shape[0] - y)))
    finally:
        if os.path.exists(f) and not any(int(expnum) == t[3] and ccd == t[4] for t in fetch.IMAGES): os.remove(f)

if __name__ == '__main__':
    res = {}
    for t in fetch.IMAGES:
        m = json.load(open(OUT + f'meas_{t[0]}_{t[3]}.json'))
        if not m.get('found'): continue
        b = m['ties']['B6']; ra, de = b['ra'], b['dec']; night = m['date_obs'][:10]
        key = t[0] + '_' + night
        if key in res: continue
        rows = []
        for layer in ('ls-dr11', 'ls-dr10'):
            try: rows += [r + (layer,) for r in listing(ra, de, layer)]
            except Exception as e: print('listing failed', layer, e)
        seen = set(); cand = []
        for r in sorted(rows, key=lambda r: (-(r[2] in 'riz'), -float(r[3]))):
            d6 = r[4][4:10]
            if r[0] in seen: continue
            seen.add(r[0])
            # other nights only (file-name date within 1 day of this night counts as the same night)
            from datetime import date
            dn = date(2000 + int(d6[:2]), int(d6[2:4]), int(d6[4:6])); d0 = date(*map(int, night.split('-')))
            if abs((dn - d0).days) <= 1: continue
            cand.append(r)
        cand = cand[:NMAX]
        with ThreadPoolExecutor(3) as ex: out = list(ex.map(lambda r: forced(r[0], r[1], r[5], ra, de), cand))
        res[key] = dict(ra=ra, dec=de, n_listed=len(seen), checked=out)
        print(key, 'listed', len(seen), [(o.get('filter'), o.get('date_obs', '')[:10], o.get('exptime'), round(o.get('forced_sn', np.nan), 1), round(o.get('max_smoothed_sn_within_1p5arcsec', np.nan), 1), o.get('approx_5sigma_limit_mag') and round(o['approx_5sigma_limit_mag'], 1), o.get('note')) for o in out], flush=True)
        json.dump(res, open(OUT + 'empty_check.json', 'w'), indent=1)
