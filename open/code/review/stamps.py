"""Reviewer test 2: the pixels at each claimed place, measured with a program of its own (no code of the session is imported).
stamps.py NO OBS.json OUTDIR   For each place: find the DECam chip in the Legacy Surveys viewer list by time, load it, measure
aperture S/N at the place (radius 4 px, noise from 300 apertures in empty sky nearby), the concentration against stars of the chip,
masked pixels, and the same aperture at the same sky place in up to two chips of other nights. Writes OUTDIR/NO.json and NO.png. Images are deleted."""
import sys, os, re, json, gzip, time, numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
no, obsf, out = sys.argv[1:4]; os.makedirs(out + '/img', exist_ok=True); LV = 'https://www.legacysurvey.org/viewer/'; UA = {'User-Agent': 'astro-research-client/1.0'}
def get(u, **k):
    for i in range(4):
        try:
            r = requests.get(u, headers=UA, timeout=(10, 120), **k)
            if r.status_code == 200: return r.content
            e = 'HTTP %d' % r.status_code
        except Exception as x: e = repr(x)[:80]
        time.sleep(4 * (i + 1))
    raise RuntimeError(e)
def listing(ra, de):
    t = get(LV + 'exposures/', params=dict(ra='%.5f' % ra, dec='%.5f' % de, layer='ls-dr11')).decode(); L = []
    for c, b, rest in re.findall(r'/viewer/ccd/ls-dr11/(decam-\d+-\w+)\.xhtml[^>]*>decam (\w+) (.*?)(?=/viewer/ccd/|\Z)', t, re.S):
        m = re.search(r'MJD ([\d.]+)', rest); s = re.search(r'([\d.]+) sec', rest)
        if m: L.append((c, b, float(m[1]), float(s[1]) if s else 0.))
    return sorted(set(L), key=lambda q: q[2])
def load(c):
    r = []
    for kind in ('image', 'dq'):
        b = get(LV + kind + '-data/ls-dr11/' + c); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; f = '%s/img/%s.%s.fits' % (out, c, kind); open(f, 'wb').write(b); h = fits.open(f, memmap=False); r.append((h[-1].data.copy(), h[-1].header, h[0].header)); h.close(); os.remove(f)
    return r[0][0].astype(float), r[1][0], WCS(r[0][1]), r[0][2]
def ap(a, x, y, r):
    i, j = int(round(x)), int(round(y)); n = int(r) + 2; yy, xx = np.mgrid[j - n:j + n + 1, i - n:i + n + 1]; k = np.hypot(xx - x, yy - y) <= r; return a[j - n:j + n + 1, i - n:i + n + 1][k].sum()
def measure(a, q, x, y, R=4., seek=True):
    """S/N in an aperture; noise is the scatter of the same aperture at 300 unmasked sky places within 150 px."""
    ny, nx = a.shape
    if not (30 < x < nx - 30 and 30 < y < ny - 30): return None
    i, j = int(round(x)), int(round(y)); b = a[max(j - 150, 0):j + 151, max(i - 150, 0):i + 151]; qb = q[max(j - 150, 0):j + 151, max(i - 150, 0):i + 151]; sky = np.median(b[qb == 0]) if (qb == 0).any() else 0.; a2 = a - sky
    if seek:                                             # centre: brightest 3x3 mean within 3 px
        from scipy.ndimage import uniform_filter
        s = uniform_filter(a2[j - 4:j + 5, i - 4:i + 5], 3)[1:-1, 1:-1]; jj, ii = np.unravel_index(s.argmax(), s.shape); c = a2[j - 3 + jj - 2:j - 3 + jj + 3, i - 3 + ii - 2:i - 3 + ii + 3]; c = np.maximum(c, 0); yy, xx = np.mgrid[-2:3, -2:3]; x, y = i - 3 + ii + (c * xx).sum() / max(c.sum(), 1e-9), j - 3 + jj + (c * yy).sum() / max(c.sum(), 1e-9)
    rng = np.random.default_rng(1); v = []
    for _ in range(3000):
        u, w = rng.uniform(-140, 140, 2); X, Y = x + u, y + w
        if np.hypot(u, w) < 12 or not (10 < X < nx - 10 and 10 < Y < ny - 10): continue
        J, I = int(round(Y)), int(round(X))
        if q[J - 5:J + 6, I - 5:I + 6].any(): continue
        v.append(ap(a2, X, Y, R))
        if len(v) >= 300: break
    v = np.array(v); med = np.median(v); sd = 1.4826 * np.median(abs(v - med)); f = ap(a2, x, y, R) - med; f2 = ap(a2, x, y, 2.) - med * 4 / R**2; f8 = ap(a2, x, y, 8.) - med * 64 / R**2
    J, I = int(round(y)), int(round(x)); return dict(x=round(float(x), 2), y=round(float(y), 2), sn=round(float(f / sd), 1), conc=round(float(f2 / f), 2) if f > 0 else None, wide=round(float(f8 / f), 2) if f > 0 else None, masked=int((q[J - 3:J + 4, I - 3:I + 4] != 0).sum()), peak_over_sd_pix=round(float(a2[J - 1:J + 2, I - 1:I + 2].max() / (1.4826 * np.median(abs(b[qb == 0] - sky)))), 1), nsky=len(v))
def starconc(a, q):
    """Concentration (flux in 2 px over flux in 4 px) of bright unsaturated stars: median and spread."""
    from scipy.ndimage import maximum_filter
    s = a[::1]; med = np.median(s[::7, ::7]); sd = 1.4826 * np.median(abs(s[::7, ::7] - med)); pk = np.argwhere((a == maximum_filter(a, 15)) & (a - med > 60 * sd) & (a - med < 20000)); c = []
    for j, i in pk[:400]:
        if 40 < i < a.shape[1] - 40 and 40 < j < a.shape[0] - 40 and not q[j - 6:j + 7, i - 6:i + 7].any():
            m = measure(a, q, i, j, seek=True)
            if m and m['conc'] and m['wide'] and m['wide'] < 1.35: c.append(m['conc'])
    return (round(float(np.median(c)), 2), round(float(np.std(c)), 2), len(c)) if len(c) > 4 else None
obs = json.load(open(obsf)); res = []; cache = {}; fig, ax = plt.subplots(len(obs), 3, figsize=(6.3, 2.1 * len(obs)), squeeze=False)
def chip(c):
    if c not in cache:
        if len(cache) > 5: cache.pop(next(iter(cache)))
        cache[c] = load(c)
    return cache[c]
for n, o in enumerate(obs):
    m, ra, de = o[:3]; L = listing(ra, de); det = [q for q in L if abs(q[2] + q[3] / 172800 - m) < .0015] or [q for q in L if abs(q[2] - m) < .003]; R = dict(mjd=m, ra=ra, dec=de)
    if len(o) > 5 and str(o[5]).startswith('decam-'): det = [(o[5], o[6], m, 0.)]; R['note'] = 'chip named by hand, not in the viewer list at this place'
    if not det: R['error'] = 'no chip in the list at this time'; res.append(R); print(R, flush=True); continue
    c, band = det[0][:2]; a, q, w, h = chip(c); x, y = w.all_world2pix([[ra, de]], 0)[0]; R.update(chip=c, band=band, exptime=det[0][3], claimed_xy=[round(float(x), 1), round(float(y), 1)], det=measure(a, q, x, y), fixed=measure(a, q, x, y, seek=False), stars=starconc(a, q))
    if R['det']: r2 = w.all_pix2world([[R['det']['x'], R['det']['y']]], 0)[0]; R['shift_arcsec'] = round(float(np.hypot((r2[0] - ra) * np.cos(np.radians(de)), r2[1] - de) * 3600), 2)
    def show(k, a, x, y, t):
        i, j = int(round(x)), int(round(y)); s = a[j - 20:j + 21, i - 20:i + 21]; md = np.median(s); sd = 1.4826 * np.median(abs(s - md)); ax[n, k].imshow(s, origin='lower', cmap='gray', vmin=md - 2 * sd, vmax=md + 8 * sd); ax[n, k].set_title(t, fontsize=6); ax[n, k].plot([20], [20], marker='o', mfc='none', mec='r', ms=14, mew=.5)
    show(0, a, x, y, '%s %s %.3f det S/N %s' % (c, band, m, R['det'] and R['det']['sn']))
    oth = sorted([q for q in L if abs(q[2] - m) > .6], key=lambda q: -(q[3] * (3 if q[1] == band else 1) * (1 if q[1] in 'gri' else .5)))[:2]; R['other'] = []
    for k, qq in enumerate(oth):
        try:
            a2, q2, w2, h2 = chip(qq[0]); x2, y2 = w2.all_world2pix([[ra, de]], 0)[0]; mm = measure(a2, q2, x2, y2, seek=False); R['other'].append(dict(chip=qq[0], band=qq[1], mjd=qq[2], exptime=qq[3], m=mm))
            if mm: show(k + 1, a2, x2, y2, '%s %s %.1f S/N %s' % (qq[0], qq[1], qq[2], mm['sn']))
        except Exception as e: R['other'].append(dict(chip=qq[0], error=repr(e)[:80]))
    res.append(R); print(json.dumps(R), flush=True); json.dump(res, open('%s/%s.json' % (out, no), 'w'), indent=0)
for b in ax.ravel(): b.set_xticks([]); b.set_yticks([])
fig.tight_layout(); fig.savefig('%s/%s.png' % (out, no), dpi=110)
