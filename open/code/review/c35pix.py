"""Reviewer, C35: the CFHT cut-outs of the session measured with a program of its own: aperture S/N at each claimed place (radius 5 px, noise from 300 empty
apertures), the same sky place in the image of the neighbouring night where the cut-out holds it, the sharpest pixel (cosmic ray test), and Pan-STARRS DR1 sources within 6 arcsec.
c35pix.py S_DIR OBS.json OUT.png"""
import sys, glob, json, warnings, numpy as np, requests
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
warnings.filterwarnings('ignore'); S = sys.argv[1]; obs = json.load(open(sys.argv[2])); F = sorted(glob.glob(S + '/work/c35/cfht/*.fits')); rng = np.random.default_rng(3); vv, uu = np.mgrid[-30:31, -30:31]
def exts(f):
    for h in fits.open(f)[1:]:
        yield h.name, h.data.astype(float), WCS(h.header), h.header
def mjd_of(f):
    h = fits.getheader(f, 0); return float(h.get('MJD-OBS', 0)) + float(h.get('EXPTIME', 0)) / 172800
def meas(a, x, y, seek=True):
    ny, nx = a.shape
    if not (35 < x < nx - 35 and 35 < y < ny - 35): return None
    i, j = int(round(x)), int(round(y)); b = a[j - 30:j + 31, i - 30:i + 31]
    big = a[max(j - 200, 0):j + 200, max(i - 200, 0):i + 200]; sky = np.median(big); sdp = 1.4826 * np.median(abs(big - sky))
    if seek:
        c = np.where(np.hypot(uu, vv) <= 6, b - sky, -1e9); jj, ii = np.unravel_index(np.argmax(c), c.shape); w = np.clip(b - sky, 0, None) * (np.hypot(uu - (ii - 30), vv - (jj - 30)) <= 4); x, y = i + (w * uu).sum() / w.sum(), j + (w * vv).sum() / w.sum(); i, j = int(round(x)), int(round(y)); b = a[j - 30:j + 31, i - 30:i + 31]
    r = np.hypot(uu - (x - i), vv - (y - j)); f = (b - sky)[r <= 5].sum(); f2 = (b - sky)[r <= 2].sum(); V = []
    for _ in range(4000):
        X, Y = rng.uniform(10, nx - 10), rng.uniform(10, ny - 10)
        if np.hypot(X - x, Y - y) < 15: continue
        I, J = int(X), int(Y); q = a[J - 5:J + 6, I - 5:I + 6]
        if q.shape == (11, 11): V.append((q - sky)[np.hypot(*np.mgrid[-5:6, -5:6]) <= 5].sum())
        if len(V) >= 300: break
    V = np.array(V); sd = 1.4826 * np.median(abs(V - np.median(V))); return dict(x=float(x), y=float(y), sn=round(float((f - np.median(V)) / sd), 1), conc=round(float(f2 / f), 2) if f > 0 else None, peak_pix_sigma=round(float((b - sky)[r <= 3].max() / sdp), 1), stamp=b - sky, sdp=sdp)
R = []; fig, ax = plt.subplots(2, len(obs), figsize=(1.9 * len(obs), 4), squeeze=False)
for n, o in enumerate(obs):
    m, ra, de = o[:3]; got = None; other = []
    for f in F:
        for name, a, w, h in exts(f):
            x, y = map(float, w.all_world2pix(ra, de, 0)); t = mjd_of(f)
            if abs(t - m) < .002:
                q = meas(a, x, y)
                if q: got = (f.split('/')[-1], name, q, w)
            elif abs(t - m) < 3:
                q = meas(a, x, y, seek=False)
                if q: other.append((f.split('/')[-1], name, round(t - m, 3), q))
    r = dict(date=Time(m, format='mjd').iso[:16], ra=ra, dec=de)
    if got:
        q = got[2]; r2, d2 = got[3].all_pix2world(q['x'], q['y'], 0); r.update(image=got[0], ccd=got[1], sn=q['sn'], conc=q['conc'], peak_pix_sigma=q['peak_pix_sigma'], shift_arcsec=round(float(np.hypot((r2 - ra) * np.cos(np.radians(de)), d2 - de) * 3600), 2)); ax[0, n].imshow(q['stamp'], origin='lower', cmap='gray', vmin=-2 * q['sdp'], vmax=8 * q['sdp']); ax[0, n].set_title('%s %s S/N %s' % (got[0][:7], r['date'][:10], q['sn']), fontsize=5)
    r['same_place_other_night'] = [(a, b, c, d['sn']) for a, b, c, d in other]
    if other: d = other[0][3]; ax[1, n].imshow(d['stamp'], origin='lower', cmap='gray', vmin=-2 * d['sdp'], vmax=8 * d['sdp']); ax[1, n].set_title('%s, %+.2f d: S/N %s' % (other[0][0][:7], other[0][2], d['sn']), fontsize=5)
    try:
        t = requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=II/349/ps1&-c=%.6f%+.6f&-c.rs=6&-out=RAJ2000,DEJ2000,gmag,rmag,imag,Nd&-out.max=20' % (ra, de), headers={'User-Agent': 'astro-research-client/1.0'}, timeout=30).text; P = [l.split('\t') for l in t.splitlines() if l[:1].isdigit()]; r['ps1_within_6_arcsec'] = [[round(float(np.hypot((float(p[0]) - ra) * np.cos(np.radians(de)), float(p[1]) - de) * 3600), 1)] + [v.strip() for v in p[2:]] for p in P]
    except Exception as e: r['ps1_within_6_arcsec'] = 'failed ' + repr(e)[:60]
    R.append(r); print(json.dumps(r), flush=True)
for b in ax.ravel(): b.set_xticks([]); b.set_yticks([])
fig.tight_layout(); fig.savefig(sys.argv[3], dpi=110); json.dump(R, open(sys.argv[3].replace('.png', '.json'), 'w'), indent=0)
