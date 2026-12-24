"""Single exposures under RULES-A13-SINGLE. single.py EXP.json LEGACY.json OUTDIR OUT.json"""
import sys, json, io, gzip, time, re, warnings, numpy as np, requests, core
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
from onchip_lib import inside
PAD = float(__import__("os").environ.get("PAD", 1.)); warnings.filterwarnings('ignore'); SES = requests.Session(); DEEP = dict(r=22.4, g=23.2, z=22.0)
def get(u, p=None, n=6):
    for k in range(n):
        try:
            r = SES.get(u, params=p, timeout=90)
            if r.ok: return r
        except requests.RequestException: pass
        time.sleep(2 + k)
    raise RuntimeError('no answer ' + u[:80])
def image(ccd, layer, d):
    f = d / (ccd.replace(' ', '_') + '.fits')
    if not f.exists(): b = get(f'https://www.legacysurvey.org/viewer/image-data/{layer}/{ccd.replace(" ", "-")}').content; f.write_bytes(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
    h = next(x for x in fits.open(f)[::-1] if x.data is not None and x.data.ndim == 2); return np.array(h.data, float), WCS(h.header), h.header
def stars(ra, de, rad, d):
    f = d / f'st_{ra:.3f}_{de:.3f}.json'
    if not f.exists():
        t = get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv', {'-source': 'I/355/gaiadr3', '-c': f'{ra:.5f} {de:+.5f}', '-c.rd': rad, '-out': 'RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag', '-out.max': 9999, 'Gmag': '<20.5'}).text; q = [[float(x) if x.strip() else 0. for x in l.split('\t')] for l in t.splitlines() if re.match(r'\s*\d', l)]
        t = get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv', {'-source': 'II/349/ps1', '-c': f'{ra:.5f} {de:+.5f}', '-c.rd': rad, '-out': 'RAJ2000,DEJ2000,gmag,rmag,zmag', '-out.max': 9999, 'rmag': '16..20.5'}).text; p = [[float(x) if x.strip() else 99. for x in l.split('\t')] for l in t.splitlines() if re.match(r'\s*\d', l)]
        f.write_text(json.dumps([q, p]))
    q, p = json.loads(f.read_text()); return np.array([x for x in q if len(x) == 5]), np.array([x for x in p if len(x) == 5])
def cent(a, x, y, s, n=6):
    """Gaussian-weighted centre; returns x, y, flux in 2.5 s radius, second-moment width."""
    for _ in range(n):
        i, j = int(round(x)), int(round(y)); r = int(4 * s) + 2
        if not (r < i < a.shape[1] - r - 1 and r < j < a.shape[0] - r - 1): return None
        c = a[j - r:j + r + 1, i - r:i + r + 1]; Y, X = np.mgrid[j - r:j + r + 1, i - r:i + r + 1]; w = np.exp(-((X - x)**2 + (Y - y)**2) / 2 / s**2) * c; t = w.sum()
        if t <= 0: return None
        dx, dy = (w * (X - x)).sum() / t, (w * (Y - y)).sum() / t; x += 2 * dx; y += 2 * dy
        if np.hypot(dx, dy) > 3 * s: return None
    m2 = (w * ((X - x)**2 + (Y - y)**2)).sum() / t / 2; wd = np.sqrt(1 / max(1 / m2 - 1 / s**2, 1e-6)) if 0 < m2 < s * s else 9 * s; return x, y, c[np.hypot(X - x, Y - y) < 2.5 * s].sum(), wd
def prep(h, d):
    a, w, hd = image(h['ccd'], h['layer'], d); bad = ~np.isfinite(a) | (a == 0); med = np.median(a[~bad]); a = np.where(bad, 0, a - med); ny, nx = a.shape; c = w.all_pix2world([[nx / 2, ny / 2]], 0)[0]; G, P = stars(float(c[0]), float(c[1]), .3, d); px = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600; yr = (h['mjd'] - 57388) / 365.25
    ra = G[:, 0] + G[:, 2] * yr / 3.6e6 / np.cos(np.radians(G[:, 1])); de = G[:, 1] + G[:, 3] * yr / 3.6e6; x, y = w.all_world2pix(ra, de, 0); ok = (x > 30) & (x < nx - 30) & (y > 30) & (y < ny - 30) & (G[:, 4] > 16.5) & (G[:, 4] < 19.5); s0 = .6 / px; W = [cent(a, x[i], y[i], s0 * 1.4) for i in np.where(ok)[0][:250]]; s = np.median([q[3] for q in W if q and q[3] < 5 * s0]) if any(W) else s0
    W = [(i, cent(a, x[i], y[i], s)) for i in np.where(ok)[0][:400]]; W = [(i, q) for i, q in W if q and .7 * s < q[3] < 1.4 * s]; o = np.array([[ (q[0] - x[i]), (q[1] - y[i])] for i, q in W]); sh = np.median(o, 0); sc = 1.48 * np.median(abs(o - sh), 0) * px
    K = lambda b: gaussian_filter(b, s); f = K(a); return dict(a=a, w=w, bad=bad, s=float(s), px=float(px), sh=sh, tie=dict(n=len(W), scatter=[round(float(v), 3) for v in sc], shift_arcsec=[round(float(v * px), 3) for v in sh]), F=f, P=P, x=x, y=y)
def local(I, x, y, half):
    """S/N map around a place: filter value over the spread of blank sky within 1 arcmin."""
    r = int(60 / I['px']); i, j = int(round(x)), int(round(y)); q = (slice(max(j - r, 0), j + r + 1), slice(max(i - r, 0), i + r + 1)); f, b = I['F'][q], I['bad'][q]; v = f[~b]; m = np.median(v)
    for _ in range(6): sd = 1.4826 * np.median(abs(v - m)); v = v[abs(v - m) < 4 * sd]; m = np.median(v)
    r = half; yy, xx = np.mgrid[j - r:j + r + 1, i - r:i + r + 1]; ok = (yy >= 0) & (xx >= 0) & (yy < I['F'].shape[0]) & (xx < I['F'].shape[1]); S = np.full(yy.shape, -9.); S[ok] = (I['F'][yy[ok], xx[ok]] - m) / sd; S[ok] = np.where(I['bad'][yy[ok], xx[ok]], -9, S[ok]); return S, xx, yy, sd, m
def zp(I, filt):
    P = I['P']; k = dict(g=2, r=3, z=4)[filt]; x, y = I['w'].all_world2pix(P[:, 0], P[:, 1], 0); x += I['sh'][0]; y += I['sh'][1]; ny, nx = I['F'].shape; ok = (x > 30) & (x < nx - 30) & (y > 30) & (y < ny - 30) & (P[:, k] > 17.5) & (P[:, k] < 20); v = [P[i, k] + 2.5 * np.log10(I['F'][int(round(y[i])), int(round(x[i]))]) for i in np.where(ok)[0] if I['F'][int(round(y[i])), int(round(x[i]))] > 0]; return float(np.median(v)), float(1.48 * np.median(abs(np.array(v) - np.median(v)))), len(v)
def region(I, ra, de, sig):
    x, y = I['w'].all_world2pix([ra], [de], 0); return float(x[0] + I['sh'][0]), float(y[0] + I['sh'][1]), 2.45 * sig[0] + PAD, 2.45 * sig[1] + PAD
def sky(I, xx, yy, ra, de):
    r, d = I['w'].all_pix2world(np.ravel(xx) - I['sh'][0], np.ravel(yy) - I['sh'][1], 0); return ((r - ra) * np.cos(np.radians(de)) * 3600).reshape(np.shape(xx)), ((d - de) * 3600).reshape(np.shape(xx))
def peak(I, ra, de, sig):
    x, y, A, B = region(I, ra, de, sig); h = int((max(A, B) + 1) / I['px']) + 2; ny, nx = I['F'].shape
    if not (h < x < nx - h and h < y < ny - h): return None
    S, xx, yy, sd, m = local(I, x, y, h); e, n = sky(I, xx, yy, ra, de); i = (e / A)**2 + (n / B)**2 <= 1; S2 = np.where(i, S, -99); k = np.unravel_index(S2.argmax(), S.shape); q = cent(I['a'], xx[k], yy[k], I['s']); o = dict(sn=float(S2[k]), x=float(xx[k]), y=float(yy[k]), val=float(I['F'][yy[k], xx[k]] - m), blank=float((S[i] < -5).mean()))
    if q: ee, nn = sky(I, np.array([q[0]]), np.array([q[1]]), ra, de); o.update(width=round(q[3] / I['s'], 2), cx=q[0], cy=q[1], dE=round(float(ee[0]), 2), dN=round(float(nn[0]), 2), ra=ra + float(ee[0]) / 3600 / np.cos(np.radians(de)), dec=de + float(nn[0]) / 3600)
    else: o['width'] = 99.
    j, i = int(yy[k]), int(xx[k]); c = I['a'][j - 3:j + 4, i - 3:i + 4]; o['pixels'] = int((c > .3 * c.max()).sum()); return o
def at(I, ra, de):
    """Highest S/N within 1.0 arcsec of a place."""
    x, y = I['w'].all_world2pix([ra], [de], 0); x, y = float(x[0] + I['sh'][0]), float(y[0] + I['sh'][1]); ny, nx = I['F'].shape
    if not (8 < x < nx - 8 and 8 < y < ny - 8): return None
    S, xx, yy, sd, m = local(I, x, y, int(1.5 / I['px']) + 1); return float(S[np.hypot(xx - x, yy - y) * I['px'] <= 1.].max())
star = lambda o: o is not None and o['sn'] >= 5 and .7 <= o['width'] <= 1.4 and o['pixels'] >= 5
def run(hits, J, times, d, nshift=200, seed=5):
    out = []; IM = {}
    def im(h):
        if h['ccd'] not in IM: IM[h['ccd']] = prep(h, d)
        return IM[h['ccd']]
    with ThreadPoolExecutor(4) as p: list(p.map(lambda h: image(h['ccd'], h['layer'], d), hits))
    for h in hits:
        IM.clear()
        try: I = im(h)
        except Exception as e: out.append({**h, 'error': repr(e)[:200]}); continue
        z, zs, nz = zp(I, h['filt']); o = peak(I, h['ra'], h['dec'], h['sig']); m0 = DEEP[h['filt']]; R = {**h, 'seeing': round(I['s'] * 2.355 * I['px'], 2), 'tie': I['tie'], 'zp_scatter': round(zs, 3), 'peak': o}
        x, y, A, B = region(I, h['ra'], h['dec'], h['sig']); rg = np.random.default_rng(seed); amp = 10**(-.4 * (m0 - z)); sd = local(I, x, y, 5)[3]; R['expected_sn'] = round(amp / sd, 1); found = 0; ny, nx = I['F'].shape; nn = 0
        L = [(rg.uniform(-55, 55), rg.uniform(-55, 55)) for _ in range(200)]                              # planted: the filter is linear, so the peak of a source is added to the filtered map
        for a, b in L:
            u, v = x + a / I['px'], y + b / I['px']; i, j = int(round(u)), int(round(v))
            if not (12 < i < nx - 12 and 12 < j < ny - 12) or I['bad'][j, i]: continue
            nn += 1; Y, X = np.mgrid[j - 9:j + 10, i - 9:i + 10]; S = (I['F'][j - 9:j + 10, i - 9:i + 10] + amp * np.exp(-((X - u)**2 + (Y - v)**2) / 4 / I['s']**2)) / sd; k = np.unravel_index(S.argmax(), S.shape); found += S[k] >= 5 and np.hypot(X[k] - u, Y[k] - v) * I['px'] <= 1.5
        R['planted_found'] = round(found / max(nn, 1), 2); R['deep'] = R['planted_found'] >= .5
        if o: R['mag'] = round(float(z - 2.5 * np.log10(max(o['val'], 1e-9))), 2)
        q = (o['ra'], o['dec']) if o and 'ra' in o else (h['ra'], h['dec']); oth = [dict(ccd=k, **t) for k, t in times.items() if abs(t['mjd'] - h['mjd']) > .7 and k in J and all(inside(q[0] + a / 60, q[1] + b / 60, J[k]['poly']) for a, b in ((0, 0), (.1, 0), (-.1, 0), (0, .1), (0, -.1)))]; oth.sort(key=lambda t: (t['filt'] != h['filt'], abs(t['mjd'] - h['mjd']))); R['others'] = []; keep = []
        for t in oth[:7]:
            try: I2 = im(t)
            except Exception: continue
            z2 = zp(I2, t['filt'])[0]; xy = region(I2, *q, (0, 0)); sd2 = local(I2, xy[0], xy[1], 5)[3]; e = 10**(-.4 * (DEEP[t['filt']] - z2)) / sd2; v = at(I2, *q); keep.append((I2, e)); R['others'].append(dict(ccd=t['ccd'], mjd=t['mjd'], filt=t['filt'], expected_sn=round(e, 1), sn=None if v is None else round(v, 1)))
        lim = min(R['expected_sn'], 7.) * .8
        def empty(ra, de, KK): v = [at(i2, ra, de) for i2, e in KK if e >= lim]; v = [a for a in v if a is not None]; return sum(a < 3.5 for a in v) >= 2 and all(a < 5 for a in v)
        R['c1'], R['c2'] = bool(o and o['sn'] >= 5), bool(star(o)); R['c3'] = bool(empty(*q, keep)) if o else False; n = c = 0; rg = np.random.default_rng(seed + 1)
        while n < nshift and c < 4000:
            c += 1; a, b = rg.uniform(-150, 150, 2)
            if np.hypot(a / (A + 1), b / (B + 1)) < 2: continue
            r2, d2 = h['ra'] + a / 3600 / np.cos(np.radians(h['dec'])), h['dec'] + b / 3600; o2 = peak(I, r2, d2, h['sig'])
            if o2 is None: continue
            n += 1; R['shift_pass'] = R.get('shift_pass', 0) + bool(star(o2) and 'ra' in o2 and empty(o2['ra'], o2['dec'], keep))
        R['shift_n'] = n; R['c4'] = n >= 100 and R['shift_pass'] <= .02 * n; R['passes'] = bool(R['deep'] and R['c1'] and R['c2'] and R['c3'] and R['c4']); out.append(R)
        print(h['ccd'], np.datetime64('1858-11-17') + int(h['mid']), 'seeing', R['seeing'], 'tie', R['tie']['n'], R['tie']['scatter'], 'expected S/N', R['expected_sn'], 'planted found', R['planted_found'], '| peak S/N %.1f width %s at %s, %s mag %s' % (o['sn'], o['width'], o.get('dE'), o.get('dN'), R.get('mag')) if o else '| off', '| other nights', [(t['filt'], t['expected_sn'], t['sn']) for t in R['others']], '| 1-4', R['c1'], R['c2'], R['c3'], R['c4'], R.get('shift_pass'), '/', n, '| PASS' if R['passes'] else '| no', flush=True)
    return out, IM
if __name__ == '__main__':
    A = sys.argv[1:]; d = Path(A[2]); hits = json.load(open(A[0])); J = json.load(open(A[1]))['ccds']; T = json.load(open(A[0].replace('exp_', 'times_'))); hits = [h for i, h in enumerate(hits) if len(A) < 5 or str(i) in A[4].split(',')]; r, _ = run(hits, J, T, d); json.dump(r, open(A[3], 'w'), indent=1, default=lambda o: o.item())
