"""Which chips of the Legacy Surveys DR11 tables (DECam, Mosaic3, Bok) hold part of an orbit cloud, within DAYS of the sector? No image is opened.
ccds.py DAYS OUT.json : one row per exposure and peak: share of the cloud on its chips, depth, chips."""
import sys, json, numpy as np, os
from astropy.io import fits
from multiprocessing import Pool
import cloud
CAT = os.environ.get('OPEN_CAT', 'cat'); DAYS = float(sys.argv[1]) if len(sys.argv) > 1 else 60
def load():
    f = f'{CAT}/ccds.npz'
    if not os.path.exists(f):
        out = {}; K = 'mjd_obs ra dec crval1 crval2 crpix1 crpix2 cd1_1 cd1_2 cd2_1 cd2_2 width height exptime fwhm ccdzpt sig1 expnum image_hdu'.split(); A = {k: [] for k in K}; N = {k: [] for k in ('image_filename', 'ccdname', 'filter', 'camera')}
        for n in ('decam', 'mosaic', '90prime'):
            p = f'{CAT}/survey-ccds-{n}-dr11.fits'                       # unpacked, read through a memory map
            d = fits.open(p, memmap=True)[1].data; m = np.asarray(d['mjd_obs']); r = np.asarray(d['ra']); e = np.asarray(d['dec']); ok = np.zeros(len(m), bool)
            for o in cloud.tracks().values():
                q = o['track']; t0 = q['btjd'][4] + 56999.5; ok |= (abs(m - t0) < 125) & (abs(e - q['dec'][4]) < 9) & (abs((r - q['ra'][4] + 180) % 360 - 180) * np.cos(np.radians(q['dec'][4])) < 9)
            ok = np.where(ok)[0]; print(n, len(d), len(ok), flush=True)
            for k in K: A[k].append(np.asarray(d[k][ok]).astype(float) if k in d.names else np.full(len(ok), np.nan))
            for k in N: N[k].append(np.asarray(d[k][ok]).astype('U90' if k == 'image_filename' else 'U12'))
        np.savez(f, **{k: np.concatenate(v) for k, v in {**A, **N}.items()})
    return dict(np.load(f))
D = None
SITE = lambda c: 'decam' if c.startswith('decam') else 'mosaic' if c.startswith('mosaic') else 'bok'
def tan(D, i, ra, de):
    r0, d0 = np.radians(D['crval1'][i]), np.radians(D['crval2'][i]); r, d = np.radians(ra), np.radians(de); c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(r - r0)
    x = np.degrees(np.cos(d) * np.sin(r - r0) / c); y = np.degrees((np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(r - r0)) / c); M = np.linalg.inv([[D['cd1_1'][i], D['cd1_2'][i]], [D['cd2_1'][i], D['cd2_2'][i]]]); return M[0, 0] * x + M[0, 1] * y + D['crpix1'][i], M[1, 0] * x + M[1, 1] * y + D['crpix2'][i]
def run(no):
    try: return run_(no)
    except ValueError as e: return no, []        # no bound orbit fits the track
def run_(no):
    global D
    if D is None: D = load()
    C = cloud.Cloud(no, n=1500, span=DAYS + 5); m = D['mjd_obs']; k = np.where(abs(m - C.mjd0) < DAYS)[0]; g = C.mjd0 + np.arange(-DAYS - 1, DAYS + 1.1, 1.); med = np.array([[np.median(np.unwrap(q[0], period=360)), np.median(q[1])] for q in (C.places(t) for t in g)]); med[:, 0] = np.unwrap(med[:, 0], period=360)
    r = np.interp(m[k], g, med[:, 0]); d = np.interp(m[k], g, med[:, 1]); near = np.hypot(((D['ra'][k] - r + 180) % 360 - 180) * np.cos(np.radians(d)), D['dec'][k] - d) < 1.; k = k[near]; E = {}
    for i in k: E.setdefault((D['image_filename'][i], round(float(m[i]), 5)), []).append(i)
    out = []
    for (f, t), L in E.items():
        i0 = L[0]; ra, de = C.places(t + D['exptime'][i0] / 172800, SITE(D['camera'][i0])); on = np.zeros(len(ra), bool); chips = []
        for i in L:
            x, y = tan(D, i, ra, de); o = (x > 5) & (x < D['width'][i] - 5) & (y > 5) & (y < D['height'][i] - 5); on |= o
            if o.mean() > .003: chips.append((str(D['ccdname'][i]), int(D['expnum'][i]), int(D['image_hdu'][i]) if np.isfinite(D['image_hdu'][i]) else -1, round(float(o.mean()), 3)))
        if on.mean() < .01: continue
        c = np.cos(np.radians(np.median(de))); x = np.c_[(ra - np.median(ra) + 180) % 360 - 180, de - np.median(de)] * [c, 1] * 3600; w = np.sqrt(np.linalg.eigvalsh(np.cov(x.T))); s1 = D['sig1'][i0]; fw = D['fwhm'][i0] * .262; Q = 22.5 - 2.5 * np.log10(5 * s1 * np.sqrt(4 * np.pi) * D['fwhm'][i0] / 2.355) if s1 > 0 else np.nan
        out.append(dict(no=no, image=f, mjd=t, day=round(t - C.mjd0, 2), exptime=float(D['exptime'][i0]), filt=str(D['filter'][i0]), camera=str(D['camera'][i0]), share=round(float(on.mean()), 3), sig=[round(float(w[1]), 1), round(float(w[0]), 1)], ra=round(float(np.median(ra)), 5), dec=round(float(np.median(de)), 5), depth5=round(float(Q), 2), fwhm=round(float(fw), 2), chips=chips))
    return no, sorted(out, key=lambda q: q['mjd'])
if __name__ == '__main__':
    D = load()
    with Pool(4) as p: R = dict(p.imap(run, list(cloud.tracks())))
    json.dump(R, open(sys.argv[2], 'w'), indent=0)
    for no, L in R.items(): print(no, cloud.tracks()[no]['name'], 'V', cloud.tracks()[no]['V'] and round(cloud.tracks()[no]['V'], 1), len(L), 'exposures;', ' '.join(f"{q['day']:+.0f}{q['filt']}{q['depth5']:.1f}/{q['share']:.2f}" for q in L)[:260])
