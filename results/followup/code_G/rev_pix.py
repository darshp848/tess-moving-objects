"""Reviewer: own pixel measurement of p1 and p2 in single DECam CCD images served by the Legacy Surveys viewer.
For each chosen night: download the CCD, measure the stars' width on the CCD, cut a stamp, delete the CCD file; the same for up to NOTH other-night images of the same sky place.
Then: matched-filter S/N map, highest peak within 2 arcsec of the listed place, free Gaussian fit (position, two widths), offset from the listed place, S/N on other nights.
Usage: rev_pix.py obs.json list.json outdir   (downloads one at a time; resumes from saved stamps)"""
import sys, json, os, gzip, time, warnings, numpy as np, requests
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter, median_filter
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
IMG = '/root/work/g_rev/img/'; H = {'User-Agent': 'python-requests research-script'}; HALF = 100; NOTH = 6
PICK = {'p1': ['c4d_180713_035806', 'c4d_190606_084903', 'c4d_191005_015224', 'c4d_221009_024630'],
        'p2': ['c4d_190517_073453', 'c4d_190606_084903', 'c4d_210921_023423', 'c4d_240627_082800']}
def g2(p, xx, yy): return p[0] * np.exp(-((xx - p[1])**2 / 2 / p[3]**2 + (yy - p[2])**2 / 2 / p[4]**2)) + p[5]
def gfit(q, x, y, n=7, sig=1.8):
    xi, yi = int(round(x)), int(round(y)); b = q[yi - n:yi + n + 1, xi - n:xi + n + 1]
    if b.shape != (2 * n + 1, 2 * n + 1) or not np.isfinite(b).all(): return None
    yy, xx = np.indices(b.shape); xx = xx + xi - n; yy = yy + yi - n
    r = least_squares(lambda p: (g2(p, xx, yy) - b).ravel(), [b.max() - np.median(b), x, y, sig, sig, np.median(b)], max_nfev=200)
    return r.x
def stars(a):
    """Median Gaussian sigma (px) of bright, unsaturated, isolated stars over the CCD."""
    S = []
    for y0 in range(100, a.shape[0] - 1000, 900):
        b = np.array(a[y0:y0 + 1000, 100:a.shape[1] - 100], float); b -= np.nanmedian(b); G = gaussian_filter(np.nan_to_num(b), 1.5); sd = 1.4826 * np.nanmedian(abs(G))
        pk = np.argwhere((G == maximum_filter(G, 31)) & (G > 60 * sd) & (G < 1500 * sd))
        for y, x in pk[:80]:
            p = gfit(b, x, y)
            if p is not None and 0.8 < abs(p[3]) < 5 and 0.8 < abs(p[4]) < 5 and abs(abs(p[3]) / abs(p[4]) - 1) < 0.25 and b[y - 7:y + 8, x - 7:x + 8].max() < 30000: S.append((abs(p[3]) * abs(p[4]))**.5)
    return (float(np.median(S)), len(S)) if S else (np.nan, 0)
def stamp(layer, ccd, ra, de, key, out):
    f = out + '/' + key + '.npz'
    if os.path.exists(f): return dict(np.load(f, allow_pickle=True))
    tmp = IMG + ccd + '.fits'
    for k in range(3):
        try:
            b = requests.get('https://www.legacysurvey.org/viewer/image-data/%s/%s' % (layer, ccd), headers=H, timeout=180).content; b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
            if b[:6] == b'SIMPLE': break
        except Exception as e: b = repr(e).encode()
        time.sleep(15)
    else: print('   no image', ccd, b[:60]); return None
    open(tmp, 'wb').write(b); h = fits.open(tmp)[-1]; a = np.array(h.data, float); w = WCS(h.header); x, y = map(float, w.all_world2pix(ra, de, 0)); xi, yi = int(round(x)), int(round(y)); os.remove(tmp)
    if not (HALF < xi < a.shape[1] - HALF and HALF < yi < a.shape[0] - HALF):
        if not (12 < xi < a.shape[1] - 12 and 12 < yi < a.shape[0] - 12): print('   place off the chip', ccd, x, y); return None
    x0, y0 = max(0, xi - HALF), max(0, yi - HALF); s = a[y0:yi + HALF + 1, x0:xi + HALF + 1]; sg, ns = stars(a)
    # local pixel scale and the E, N directions in pixels
    r1, d1 = w.all_pix2world(x + 1, y, 0); r2, d2 = w.all_pix2world(x, y + 1, 0); c = np.cos(np.radians(de))
    M = np.array([[(r1 - ra) * c, (r2 - ra) * c], [d1 - de, d2 - de]]) * 3600   # arcsec per pixel: (E, N) = M (dx, dy)
    d = dict(s=s, x=x - x0, y=y - y0, sig=sg, nstar=ns, M=M, gain=h.header.get('GAINA', h.header.get('ARAWGAIN', np.nan)), sat=h.header.get('SATURATE', np.nan)); np.savez(f, **d); return d
def snmap(s, sig):
    bad = ~np.isfinite(s) | (s == 0); bg = median_filter(np.where(bad, np.nanmedian(s[~bad]), s), 41); q = np.where(bad, 0, s - bg)
    G = gaussian_filter(q, sig); sd = 1.4826 * np.median(abs(G[~bad] - np.median(G[~bad]))); return (G - np.median(G[~bad])) / sd, q, bad
if __name__ == '__main__':
    obs = json.load(open(sys.argv[1])); L = json.load(open(sys.argv[2])); out = sys.argv[3]; R = json.load(open(out + '/pix.json')) if os.path.exists(out + '/pix.json') else {}
    for o, rows in obs.items():
        for t, ra, de, se, nm in rows:
            im = nm.split()[0]; key = o + ' ' + nm
            if im not in PICK[o] or key in R: continue
            E = L[key]; me = E[im]; d = stamp(me['layer'], me['ccd'], ra, de, o + '_' + im + '_self', out)
            if d is None: print(key, 'no stamp'); continue
            sig = float(d['sig']); M = d['M']; sc = abs(np.linalg.det(M))**.5; S, q, bad = snmap(d['s'], sig); iy, ix = np.indices(S.shape); r = np.hypot(ix - float(d['x']), iy - float(d['y'])) * sc
            m = r < 2.0; j = np.argmax(np.where(m, S, -9)); py, px = np.unravel_index(j, S.shape); p = gfit(q, px, py, sig=sig)
            off = M @ np.array([p[1] - float(d['x']), p[2] - float(d['y'])]); wd = (abs(p[3]) * abs(p[4]))**.5
            # S/N of a star-shaped weighted sum at the fitted place, noise from the pixel scatter of the stamp
            yy, xx = np.indices(q.shape); wgt = np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / 2 / sig**2); pn = 1.4826 * np.median(abs(q[~bad] - np.median(q[~bad]))); sn2 = (wgt * q).sum() / (pn * np.sqrt((wgt**2).sum()))
            # how many other places in the stamp are as high (crowding) and the peak pixel share (cosmic ray test)
            nhigh = int(((S == maximum_filter(S, 9)) & (S > S[py, px] * 0.8)).sum()); box = q[py - 1:py + 2, px - 1:px + 2]; sharp = float(q[py - 3:py + 4, px - 3:px + 4].max() / max(q[py - 3:py + 4, px - 3:px + 4].sum(), 1e-9))
            res = dict(image=im, band=me['band'], exptime=me['exptime'], ccd=me['ccd'], star_sigma_px=sig, nstar=int(d['nstar']), scale=sc, sn_map=float(S[py, px]), sn_sum=float(sn2), off_E=float(off[0]), off_N=float(off[1]),
                       width_x=abs(float(p[3])), width_y=abs(float(p[4])), width_ratio=wd / sig, peak_share=sharp, fwhm_arcsec=2.355 * wd * sc, star_fwhm_arcsec=2.355 * sig * sc, n_peaks_as_high_in_stamp=nhigh, peak_adu=float(p[0]), others=[])
            print(key, 'S/N map %.1f, sum %.1f; offset from the listed place E %+.2f N %+.2f arcsec; width %.2f x %.2f px, stars %.2f px (%d stars), ratio %.2f; peak pixel share %.2f; peaks as high in the 52 arcsec stamp: %d'
                  % (res['sn_map'], sn2, off[0], off[1], abs(p[3]), abs(p[4]), sig, int(d['nstar']), wd / sig, sharp, nhigh), flush=True)
            # other nights at the same sky place: same band first
            oth = [(e, v) for e, v in E.items() if e[4:10] != im[4:10]]; oth.sort(key=lambda z: (z[1]['band'] != me['band'], z[0])); seen = set(); n = 0
            for e, v in oth:
                if n >= NOTH: break
                if e[4:10] in seen and v['band'] != me['band']: continue
                d2 = stamp(v['layer'], v['ccd'], ra, de, o + '_' + im + '_oth_' + e, out)
                if d2 is None: continue
                s2 = float(d2['sig']) if np.isfinite(d2['sig']) else sig; S2, q2, bad2 = snmap(d2['s'], s2); sc2 = abs(np.linalg.det(d2['M']))**.5; iy, ix = np.indices(S2.shape); r2 = np.hypot(ix - float(d2['x']), iy - float(d2['y'])) * sc2; m2 = r2 < 0.6
                if not m2.any(): continue
                v_ = float(S2[m2].max()); mk = float(bad2[m2].mean()); pn2 = 1.4826 * np.median(abs(q2[~bad2] - np.median(q2[~bad2])))
                # depth relative to the detection image: noise of a star-shaped sum, both in ADU; rough because zero points differ
                res['others'].append(dict(image=e, band=v['band'], exptime=v['exptime'], sn_max_06=v_, masked=mk, star_sigma_px=s2)); seen.add(e[4:10]); n += 1
                print('      other night %s %s %3.0f s: highest S/N within 0.6 arcsec %.1f, masked share %.2f, stars %.2f px' % (e, v['band'], v['exptime'], v_, mk, s2), flush=True)
            R[key] = res; json.dump(R, open(out + '/pix.json', 'w'), indent=1)
