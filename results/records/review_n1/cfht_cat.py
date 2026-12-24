"""Reviewer, step 1a. Own source lists and own astrometric tie for the CFHT MegaCam cutouts.
cfht_cat.py CFHTDIR GAIA.csv LEGACY.fits OUT.pkl
Per frame and chip piece: sep detection, windowed centroids, affine tie (pixel -> tangent plane) to Legacy DR10 PSF
sources moved to the frame epoch with their Gaia proper motions; Gaia DR3 stars (moved to epoch) are a check only.
Tangent plane: centre RA0, DE0; xi east, eta north, arcsec."""
import sys, glob, os, pickle, csv, numpy as np, sep, warnings
from astropy.io import fits; from astropy.table import Table; from astropy.wcs import WCS
warnings.filterwarnings('ignore')
D, GA, LS, OUT = (sys.argv + [None] * 5)[1:5]
RA0, DE0 = 28.9694, 16.7407
def tan(ra, de):
    ra, de = np.radians(ra), np.radians(de); a0, d0 = np.radians(RA0), np.radians(DE0)
    c = np.sin(d0) * np.sin(de) + np.cos(d0) * np.cos(de) * np.cos(ra - a0)
    return np.degrees(np.cos(de) * np.sin(ra - a0) / c) * 3600, np.degrees((np.cos(d0) * np.sin(de) - np.sin(d0) * np.cos(de) * np.cos(ra - a0)) / c) * 3600
def untan(xi, eta):
    x, y = np.radians(xi / 3600), np.radians(eta / 3600); a0, d0 = np.radians(RA0), np.radians(DE0)
    r = np.hypot(x, y); c = np.arctan(r); r = np.where(r == 0, 1e-30, r)
    de = np.arcsin(np.cos(c) * np.sin(d0) + y * np.sin(c) * np.cos(d0) / r)
    ra = a0 + np.arctan2(x * np.sin(c), r * np.cos(d0) * np.cos(c) - y * np.sin(d0) * np.sin(c))
    return np.degrees(ra), np.degrees(de)
def catalogs(year):
    t = Table.read(LS); ra = np.array(t['ra'], float); de = np.array(t['dec'], float)
    pm = np.isfinite(t['pmra']) & (np.array(t['ref_epoch']) > 2000) & (np.array(t['pmra_ivar']) > 0)
    dt = np.where(pm, year - np.array(t['ref_epoch'], float), 0.)
    ra = ra + np.where(pm, np.nan_to_num(np.array(t['pmra'], float)), 0) * dt / 3.6e6 / np.cos(np.radians(de)); de = de + np.where(pm, np.nan_to_num(np.array(t['pmdec'], float)), 0) * dt / 3.6e6
    L = dict(xy=np.c_[tan(ra, de)], r=22.5 - 2.5 * np.log10(np.clip(np.array(t['flux_r'], float), 1e-3, None)), z=22.5 - 2.5 * np.log10(np.clip(np.array(t['flux_z'], float), 1e-3, None)), psf=np.array([str(x).strip() == 'PSF' for x in t['type']]), gaia=pm)
    g = [r for r in csv.DictReader(open(GA)) if r['pmra']]
    gra = np.array([float(r['ra']) for r in g]); gde = np.array([float(r['dec']) for r in g]); dt = year - 2016.0
    gra = gra + np.array([float(r['pmra']) for r in g]) * dt / 3.6e6 / np.cos(np.radians(gde)); gde = gde + np.array([float(r['pmdec']) for r in g]) * dt / 3.6e6
    return L, dict(xy=np.c_[tan(gra, gde)], G=np.array([float(r['phot_g_mean_mag']) for r in g]))
def affine(px, sk):
    A = np.c_[np.ones(len(px)), px]; return np.linalg.lstsq(A, sk, rcond=None)[0]
def apply(c, px): return np.c_[np.ones(len(px)), px] @ c
def aper(img, bad, x, y, r, rms, gain):
    """Aperture sum (radius r) minus the median of the good pixels in a ring 2.5r to 4r. Returns flux, formal error."""
    f, fe, fl = sep.sum_circle(img, x, y, r, err=rms, gain=gain); ny, nx = img.shape; R = int(4 * r) + 2; out = np.zeros(len(x))
    for i, (a, b) in enumerate(zip(x, y)):
        if not (np.isfinite(a) and np.isfinite(b) and 0 <= a < nx and 0 <= b < ny): out[i] = np.nan; continue
        x0, y0 = int(round(a)), int(round(b)); xs = slice(max(0, x0 - R), min(nx, x0 + R + 1)); ys = slice(max(0, y0 - R), min(ny, y0 + R + 1))
        yy, xx = np.mgrid[ys, xs]; rr = np.hypot(xx - a, yy - b); m = (rr > 2.5 * r) & (rr < 4 * r) & ~bad[ys, xs]
        out[i] = f[i] - (np.median(img[ys, xs][m]) if m.sum() > 20 else 0) * np.pi * r * r
    return out, fe
def nearest(a, b):
    from scipy.spatial import cKDTree
    d, i = cKDTree(b).query(a); return d, i
def main():
  out = {}
  for fn in sorted(glob.glob(D + '/*.fits')):
      f = fits.open(fn); h0 = f[0].header; mjd = h0['MJD-OBS'] + h0['EXPTIME'] / 2 / 86400; year = 2000 + (mjd - 51544.5) / 365.25
      L, G = catalogs(year); band = h0['FILTER'][0]; E = []
      for hd in f[1:]:
          h = hd.header; d = np.ascontiguousarray(hd.data, dtype=np.float32); bad = ~np.isfinite(d) | (d == 0); d[bad] = 0
          if (~bad).sum() < 20000: continue
          bk = sep.Background(d, mask=bad, bw=64, bh=64); s = d - bk.back()
          from scipy.ndimage import binary_dilation
          bad = binary_dilation(bad | (s < -6 * bk.globalrms), iterations=2)      # overscan and off-chip parts of the cutout
          bk = sep.Background(d, mask=bad, bw=64, bh=64); s = d - bk.back(); s[bad] = 0; rms = bk.globalrms
          sep.set_extract_pixstack(1000000)
          o = sep.extract(s, 2.0, err=rms, mask=bad, minarea=4, deblend_cont=0.005)
          r50, fl = sep.flux_radius(s, o['x'], o['y'], 6 * np.maximum(o['a'], 1), 0.5, normflux=o['flux'], subpix=5)
          xw, yw, wf = sep.winpos(s, o['x'], o['y'], 1.7)
          sn0 = o['flux'] / (rms * np.sqrt(np.maximum(o['npix'], 1)))
          w = WCS(naxis=2); w.wcs.crpix = [h['CRPIX1'], h['CRPIX2']]; w.wcs.cd = [[h['CD1_1'], h['CD1_2']], [h['CD2_1'], h['CD2_2']]]; w.wcs.crval = [h['CRVAL1'], h['CRVAL2']]; w.wcs.ctype = ['RA---TAN', 'DEC--TAN']
          ra, de = w.all_pix2world(xw, yw, 0); sk0 = np.c_[tan(ra, de)]; px = np.c_[xw, yw]
          good = (sn0 > 12) & (o['flag'] < 4) & (r50 > 1.1) & (r50 < 4)
          cat = L['xy'][L['psf'] & (L[band if band in 'rz' else 'r'] < 23.0)]
          dd = (cat[None] - sk0[good][:, None]).reshape(-1, 2); dd = dd[(np.abs(dd) < 50).all(1)]
          H, ex, ey = np.histogram2d(dd[:, 0], dd[:, 1], bins=100, range=[[-50, 50], [-50, 50]]); i, j = np.unravel_index(H.argmax(), H.shape); sh = np.array([ex[i] + .5, ey[j] + .5])
          m = (np.abs(dd - sh) < 1.5).all(1); sh = np.median(dd[m], 0)
          c = None; tol = 1.2; cur = sk0 + sh
          for it in range(5):
              dist, k = nearest(cur[good], cat); m = dist < tol
              if m.sum() < 5: break
              c = affine(px[good][m], cat[k[m]]); cur = apply(c, px); tol = max(0.3, tol / 2)
          if c is None: print(os.path.basename(fn), h['EXTNAME'], 'no tie', good.sum(), flush=True); continue
          dist, k = nearest(cur[good], cat); m = dist < 0.3; res = cur[good][m] - cat[k[m]]
          dg, kg = nearest(G['xy'], cur[good]); mg = dg < 0.5; rg = cur[good][kg[mg]] - G['xy'][mg]
          dl, kl = nearest(cat, cur); st = kl[(dl < 0.3)]; st = st[(o['flag'][st] == 0) & (o['peak'][st] < 40000) & (sn0[st] > 20)]
          print(os.path.basename(fn), band, h['EXTNAME'], 'det', len(o), 'shift %.1f %.1f' % tuple(sh), 'tie n', m.sum(), 'rms %.3f %.3f' % tuple(res.std(0)), 'gaia n', mg.sum(), 'mean %.3f %.3f rms %.3f %.3f' % (*rg.mean(0), *rg.std(0)) if mg.sum() > 1 else '', 'rms', round(float(rms), 2), flush=True)
          E.append(dict(ext=h['EXTNAME'], img=s, bad=bad, rms=float(rms), c=c, sky=cur, px=px, r50=r50, sn0=sn0, flag=o['flag'], peak=o['peak'], a=o['a'], b=o['b'], stars=st, ntie=int(m.sum()), tie_rms=res.std(0), gaia_n=int(mg.sum()), gaia_mean=rg.mean(0) if mg.sum() else None, gain=h.get('GAIN', 1.6)))
      # star width per frame from the tied Legacy PSF stars; then one aperture (radius = FWHM) and one zero point per frame
      fw = 2 * np.median(np.concatenate([e['r50'][e['stars']] for e in E])); mag = L[band]; zz = []
      for e in E:
          e['fw'] = fw; e['px'] = np.c_[sep.winpos(e['img'], e['px'][:, 0], e['px'][:, 1], fw / 2.355)[:2]]; e['sky'] = apply(e['c'], e['px'])
          e['ap'], e['ae'] = aper(e['img'], e['bad'], e['px'][:, 0], e['px'][:, 1], fw, e['rms'], e['gain'])
          sel = L['psf'] & (mag > 17.5) & (mag < 21.5); dz, kz = nearest(L['xy'][sel], e['sky']); q = (dz < 0.3) & (e['flag'][kz] == 0) & (e['ap'][kz] > 0) & (e['peak'][kz] < 40000); zz += list(mag[sel][q] + 2.5 * np.log10(e['ap'][kz][q]))
      zp = np.median(zz); zps = 1.48 * np.median(np.abs(np.array(zz) - zp))
      print(os.path.basename(fn), band, 'mid MJD %.6f' % mjd, 'FWHM %.2f px = %.2f arcsec' % (fw, fw * 0.186), 'zp(aperture r=FWHM, local sky ring 2.5-4 FWHM, Legacy %s) %.3f scatter %.3f n %d' % (band, zp, zps, len(zz)), 'header PHOT_C', h0.get('PHOT_C'), 'chips tied', [e['ext'] for e in E], flush=True)
      out[os.path.basename(fn)[:-5]] = dict(mjd=mjd, band=band, exptime=h0['EXPTIME'], phot_c=h0.get('PHOT_C'), airmass=h0.get('AIRMASS'), utc=h0['DATE-OBS'] + ' ' + h0['UTC-OBS'], pi=h0.get('PI_NAME'), obj=h0.get('OBJECT'), runid=h0.get('RUNID'), E=E, fw=fw, zp=zp, zps=zps)
  pickle.dump(out, open(OUT, 'wb'))
if __name__ == '__main__': main()
