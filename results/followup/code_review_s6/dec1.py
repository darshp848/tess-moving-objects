import sys, numpy as np, csv, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.optimize import least_squares
D = '/home/user/data/fu/review_s6/decam/'
P = [(86.0197067, 11.5984207), (85.9705359, 11.6095813)]   # D's places, night 1 and night 2
G = [(float(r['ra']), float(r['dec']), float(r['pmra'] or 0), float(r['pmdec'] or 0), float(r['phot_g_mean_mag'] or 99)) for r in csv.DictReader(open('/home/user/data/fu/review_s6/misc/gaia.csv'))]
def load(n):
    h = [q for q in fits.open(D + n + '.fits') if q.data is not None and q.data.ndim == 2][0]; return h.data.astype(float), h.header
def gfit(a, x0, y0, hw=8):
    X, Y = int(round(float(x0))), int(round(float(y0))); x0 = float(x0); y0 = float(y0); s = a[Y - hw:Y + hw + 1, X - hw:X + hw + 1]; yy, xx = np.mgrid[Y - hw:Y + hw + 1, X - hw:X + hw + 1]
    def m(p): return (p[0] * np.exp(-((xx - p[1])**2 / 2 / p[3]**2 + (yy - p[2])**2 / 2 / p[4]**2)) + p[5] - s).ravel()
    f = least_squares(m, [s.max() - np.median(s), x0, y0, 2, 2, np.median(s)]); p = f.x; return dict(amp=p[0], x=p[1], y=p[2], fx=abs(p[3]) * 2.355, fy=abs(p[4]) * 2.355, flux=2 * np.pi * p[0] * abs(p[3] * p[4]), bg=p[5])
out = {}
for n in sys.argv[1:]:
    a, h = load(n + '_ooi'); w = WCS(h); yr = 2000 + (h['MJD-OBS'] - 51544.5) / 365.25; zp = h.get('MAGZERO'); exp = h['EXPTIME']
    bg = np.nanmedian(a); sd = 1.4826 * np.nanmedian(np.abs(a - bg)); print('\n', n, 'shape', a.shape, 'MJD-OBS', h['MJD-OBS'], 'exp', exp, 'zp', zp, 'sky sd', round(sd, 2), 'FWHM hdr', h.get('FWHM'), 'CCD', h.get('DETPOS'), h.get('CCDNUM'))
    # stars: Gaia 17 to 20.5
    st = []
    for ra, de, pr, pd, g in G:
        if not 17 < g < 20.5: continue
        ra2 = ra + pr / 3.6e6 * (yr - 2016) / np.cos(np.radians(de)); de2 = de + pd / 3.6e6 * (yr - 2016); x, y = w.all_world2pix(ra2, de2, 0)
        if not (12 < x < a.shape[1] - 12 and 12 < y < a.shape[0] - 12): continue
        try: f = gfit(a, x, y)
        except Exception: continue
        if np.hypot(f['x'] - x, f['y'] - y) < 3 and 2 < f['fx'] < 9 and f['amp'] > 20 * sd: st.append((ra2, de2, f['x'], f['y'], f['fx'], f['fy'], g, zp - 2.5 * np.log10(f['flux']) if zp else 0, x, y))
    st = np.array(st); dx, dy = st[:, 2] - st[:, 8], st[:, 3] - st[:, 9]; print('  Gaia stars', len(st), 'WCS offset px', np.median(dx).round(3), np.median(dy).round(3), 'scatter', (1.4826 * np.median(np.abs(dx - np.median(dx)))).round(3), (1.4826 * np.median(np.abs(dy - np.median(dy)))).round(3), 'star FWHM x,y px', np.median(st[:, 4]).round(2), np.median(st[:, 5]).round(2))
    # local linear fit pixel -> tangent offsets
    def sky(x, y, c):
        d = np.hypot(st[:, 2] - x, st[:, 3] - y); k = np.argsort(d)[:40]; cd = np.cos(np.radians(c[1])); A = np.c_[np.ones(len(k)), st[k, 2] - x, st[k, 3] - y]; e = (st[k, 0] - c[0]) * cd * 3600; nn = (st[k, 1] - c[1]) * 3600
        ce, re_, _, _ = np.linalg.lstsq(A, e, rcond=None); cn, rn, _, _ = np.linalg.lstsq(A, nn, rcond=None); se = np.std(A @ ce - e); sn = np.std(A @ cn - nn); return c[0] + ce[0] / 3600 / cd, c[1] + cn[0] / 3600, se, sn, len(k)
    sig = np.median(st[:, 4:6]) / 2.355; Gs = gaussian_filter(a - bg, sig); nG = 1.4826 * np.median(np.abs(Gs - np.median(Gs)))
    q = None
    try: q = load(n.replace('ooi', 'ood') + '_ood')[0]
    except Exception: pass
    for k, c in enumerate(P):
        x, y = w.all_world2pix(c[0], c[1], 0); X, Y = int(round(float(x))), int(round(float(y)))
        if not (15 < X < a.shape[1] - 15 and 15 < Y < a.shape[0] - 15): print('  place', k + 1, 'off the cutout'); continue
        r = 4; box = Gs[Y - r:Y + r + 1, X - r:X + r + 1]; pk = box.max() / nG; print('  place of night', k + 1, 'pixel', round(float(x), 1), round(float(y), 1), 'max matched S/N within 1.0":', round(pk, 1), ' at the exact place:', round(Gs[Y, X] / nG, 1), ' 5-sigma depth mag', round(zp - 2.5 * np.log10(5 * nG * 4 * np.pi * sig**2), 2) if zp else '')
        if pk > 6:
            j = np.unravel_index(box.argmax(), box.shape); f = gfit(a, X - r + j[1], Y - r + j[0]); ra, de, se, sn, ns = sky(f['x'], f['y'], c)
            print('    Gaussian fit: FWHM x,y', round(f['fx'], 2), round(f['fy'], 2), 'mag', round(zp - 2.5 * np.log10(f['flux']), 2), 'S/N', round(Gs[Y - r + j[0], X - r + j[1]] / nG, 1), 'RA Dec (Gaia frame)', round(ra, 7), round(de, 7), 'minus D arcsec', round((ra - c[0]) * np.cos(np.radians(c[1])) * 3600, 3), round((de - c[1]) * 3600, 3), 'fit scatter', round(se, 3), round(sn, 3), 'stars', ns)
            out[(n, k)] = (h['MJD-OBS'] + exp / 2 / 86400, ra, de)
            if q is not None:
                s = q[int(f['y']) - 10:int(f['y']) + 11, int(f['x']) - 10:int(f['x']) + 11].astype(int); print('    DQ codes in 21x21 box:', dict(zip(*[v.tolist() for v in np.unique(s, return_counts=True)])))
            np.set_printoptions(linewidth=200); print('    counts above sky, 13x13:'); print((a[int(round(f['y'])) - 6:int(round(f['y'])) + 7, int(round(f['x'])) - 6:int(round(f['x'])) + 7] - f['bg']).round(0).astype(int))
    if q is not None: print('  DQ codes whole cutout:', dict(zip(*[v.tolist() for v in np.unique(q.astype(int), return_counts=True)])))
print(out)
