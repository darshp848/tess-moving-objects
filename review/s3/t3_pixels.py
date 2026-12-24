"""Test 3: own re-measurement of DECam single-exposure CCD images from the Legacy Surveys viewer. Rule: review/s3/rules.txt."""
import sys, os, gzip, json, time, numpy as np, requests, warnings
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.optimize import least_squares
warnings.simplefilter('ignore')
DIR = '/home/user/work-r/s3/ccd'; os.makedirs(DIR, exist_ok=True); UA = {'User-Agent': 'research-client/1.0'}
def fetch(kind, name):
    fn = f'{DIR}/{kind}_{name}.fits'
    if not os.path.exists(fn):
        for k in range(4):
            try:
                r = requests.get(f'https://www.legacysurvey.org/viewer/{kind}/ls-dr10/{name}', headers=UA, timeout=(15, 240))
                if r.ok and len(r.content) > 10000:
                    b = r.content; open(fn, 'wb').write(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b); break
            except requests.RequestException: pass
            time.sleep(5 * (k + 1))
        else: raise RuntimeError('no answer for ' + name)
    return fits.open(fn)
def load(name):
    h = fits.open(f'{DIR}/image-data_{name}.fits') if os.path.exists(f'{DIR}/image-data_{name}.fits') else fetch('image-data', name); d = fetch('dq-data', name)
    hd = h[-1].header.copy(); p = h[0].header
    return np.array(h[-1].data, float), np.array(d[-1].data) != 0, WCS(hd), {k: (hd.get(k) if hd.get(k) is not None else p.get(k)) for k in ('MJD-OBS', 'DATE-OBS', 'EXPTIME', 'FWHM', 'FILTER', 'CTYPE1', 'EXPNUM', 'TIME-OBS')}
def box(name, ra, dec, half=500):
    a, bad, w, hd = load(name); x, y = [float(v) for v in w.all_world2pix(ra, dec, 0)]; ix, iy = int(round(x)), int(round(y))
    if not (5 <= ix < a.shape[1] - 5 and 5 <= iy < a.shape[0] - 5): return dict(off=True, hd=hd, xy=(x, y), shape=a.shape)
    y0, y1, x0, x1 = max(0, iy - half), min(a.shape[0], iy + half + 1), max(0, ix - half), min(a.shape[1], ix + half + 1)
    s = a[y0:y1, x0:x1]; b = bad[y0:y1, x0:x1] | ~np.isfinite(s); s = np.where(b, 0, s - np.median(s[~b]))
    # local background: subtract a coarse median in the noise box later; here global median only
    fw = hd.get('FWHM'); fw = float(fw) if fw and 2 < float(fw) < 10 else 4.5; sg = fw / 2.355
    G = gaussian_filter(s, sg); Gw = gaussian_filter((~b).astype(float), sg); ok = Gw > 0.8; G = np.where(ok, G / np.maximum(Gw, .8), 0)
    px, py = x - x0, y - y0; n = (slice(max(0, int(py) - 150), int(py) + 151), slice(max(0, int(px) - 150), int(px) + 151)); g = G[n][ok[n]]
    med = np.median(g); sd = 1.4826 * np.median(np.abs(g - med)); sn = (G - med) / sd
    return dict(off=False, im=s, bad=b, ok=ok, sn=sn, sd=sd, sg=sg, w=w, x0=x0, y0=y0, px=px, py=py, hd=hd, G=G - med, share_good_at_place=float((~b[int(py) - 3:int(py) + 4, int(px) - 3:int(px) + 4]).mean()))
def gfit(B, iy, ix, r=6):
    im = B['im']
    if iy < r or ix < r or iy >= im.shape[0] - r or ix >= im.shape[1] - r: return None
    s = im[iy - r:iy + r + 1, ix - r:ix + r + 1]; g = ~B['bad'][iy - r:iy + r + 1, ix - r:ix + r + 1]; yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    if g.sum() < 120: return None
    f = lambda p: (p[0] * np.exp(-((xx - p[1])**2 + (yy - p[2])**2) / (2 * p[3]**2)) + p[4] - s)[g]
    q = least_squares(f, [max(s.max(), 1e-6), 0, 0, B['sg'], 0], bounds=([0, -4, -4, .4, -np.inf], [np.inf, 4, 4, 9, np.inf])).x
    return dict(amp=q[0], x=ix + q[1], y=iy + q[2], sigma=q[3])
def stars(B, lo, hi):
    sn = B['sn']; m = (sn == maximum_filter(sn, 15)) & (sn > lo) & (sn < hi) & B['ok']; out = []
    for iy, ix in zip(*np.where(m)):
        if np.hypot(ix - B['px'], iy - B['py']) < 12: continue
        if B['bad'][max(0, iy - 5):iy + 6, max(0, ix - 5):ix + 6].any(): continue
        q = gfit(B, iy, ix)
        if q: ra, de = B['w'].all_pix2world(q['x'] + B['x0'], q['y'] + B['y0'], 0); out.append(dict(sn=float(sn[iy, ix]), G=float(B['G'][iy, ix]), sigma=q['sigma'], ra=float(ra), dec=float(de)))
    return out
def at(B, ra, dec, rad_arcsec=1.0):
    """highest smoothed S/N within rad of a sky place, and whether it is a local peak"""
    x, y = [float(v) for v in B['w'].all_world2pix(ra, dec, 0)]; x -= B['x0']; y -= B['y0']; r = rad_arcsec / 0.2626
    yy, xx = np.indices(B['sn'].shape); m = (np.hypot(xx - x, yy - y) <= r)
    if not m.any() or not B['ok'][m].all(): return None
    v = np.where(m, B['sn'], -np.inf); iy, ix = np.unravel_index(np.argmax(v), v.shape); loc = B['sn'][iy, ix] >= B['sn'][max(0, iy - 2):iy + 3, max(0, ix - 2):ix + 3].max()
    return dict(sn=float(B['sn'][iy, ix]), iy=int(iy), ix=int(ix), local_peak=bool(loc), G=float(B['G'][iy, ix]))
def test(image, name, ra, dec, others, mjd_mid_claimed):
    R = dict(image=image, ccd=name, place=[ra, dec]); B = box(name, ra, dec); hd = B['hd']; R['header'] = {k: (str(v) if v is not None else None) for k, v in hd.items()}
    if hd.get('MJD-OBS') and hd.get('EXPTIME'):
        mid = float(hd['MJD-OBS']) + float(hd['EXPTIME']) / 2 / 86400; R['mjd_mid_header'] = mid; R['claimed_minus_header_s'] = round((mjd_mid_claimed - mid) * 86400, 1)
    if B['off']: R['result'] = 'NO TEST: place off the chip'; return R
    R['share_good_at_place'] = B['share_good_at_place']; R['seeing_sigma_px'] = B['sg']
    p = at(B, ra, dec)
    if p is None or B['share_good_at_place'] < 0.9: R['result'] = 'NO TEST: masked pixels at the place'; return R
    R['a_sn'] = round(p['sn'], 1); R['a_local_peak'] = p['local_peak']; a_ok = p['sn'] >= 5 and p['local_peak']
    q = gfit(B, p['iy'], p['ix']); st = [s for s in stars(B, 30, 500)]; R['n_stars_width'] = len(st)
    if q:
        r2, d2 = B['w'].all_pix2world(q['x'] + B['x0'], q['y'] + B['y0'], 0); dE = (float(r2) - ra) * np.cos(np.radians(dec)) * 3600; dN = (float(d2) - dec) * 3600
        R.update(my_ra=float(r2), my_dec=float(d2), b_offset_E_N=[round(dE, 3), round(dN, 3)], b_offset=round(float(np.hypot(dE, dN)), 3), width_px=round(q['sigma'], 2))
        if len(st) >= 8: R['c_width_ratio'] = round(q['sigma'] / float(np.median([s['sigma'] for s in st])), 2)
    b_ok = q is not None and R['b_offset'] <= 0.35; c_ok = ('c_width_ratio' in R) and 0.70 <= R['c_width_ratio'] <= 1.40
    cal = stars(B, 15, 500); R['d_tries'] = []; d_ok = None
    for o in others[:4]:
        try: Bo = box(o, ra, dec)
        except Exception as e: R['d_tries'].append(dict(ccd=o, note='download failed')); continue
        T = dict(ccd=o, header={k: str(v) for k, v in Bo['hd'].items() if k in ('MJD-OBS', 'EXPTIME', 'FILTER')})
        if Bo['off'] or Bo['share_good_at_place'] < 0.9 or at(Bo, ra, dec) is None: T['note'] = 'place off chip or masked'; R['d_tries'].append(T); continue
        rat = []
        for s in cal:
            v = at(Bo, s['ra'], s['dec'], 0.6)
            if v and v['G'] > 0 and v['sn'] > 5: rat.append(v['G'] / s['G'])
        T['n_common_stars'] = len(rat)
        if len(rat) < 5: T['note'] = 'fewer than 5 common stars'; R['d_tries'].append(T); continue
        ratio = float(np.median(rat)); exp_sn = p['G'] * ratio / Bo['sd']; v = at(Bo, ra, dec); T.update(flux_ratio=round(ratio, 3), expected_sn=round(float(exp_sn), 1), sn_at_place=round(v['sn'], 2))
        R['d_tries'].append(T)
        if exp_sn >= 7: d_ok = v['sn'] < 3.0; break
        T['note'] = 'too shallow to count'
    R['pass_items'] = dict(a=bool(a_ok), b=bool(b_ok), c=bool(c_ok) if 'c_width_ratio' in R else None, d=d_ok)
    R['result'] = 'FAIL' if (not a_ok or not b_ok or ('c_width_ratio' in R and not c_ok) or d_ok is False) else ('PASS' if d_ok and 'c_width_ratio' in R else 'a, b pass; not fully tested')
    return R
JOBS = {'2015': ('c4d_151227_023318', 'decam-506004-N18', 17.912608, -9.349292, ['decam-768057-N21', 'decam-793098-N21', 'decam-901814-N18', 'decam-956624-N15'], 57383.10501),
        '2017': ('c4d_171030_045329', 'decam-692416-N31', 22.835894, -7.595677, ['decam-506001-N7', 'decam-505998-S1', 'decam-696356-N31', 'decam-696357-N31'], 58056.20433),
        '2018': ('c4d_181130_040106', 'decam-797876-S16', 24.264752, -6.738673, ['decam-678984-S30', 'decam-587046-S11', 'decam-493530-S16', 'decam-484900-N3'], 58452.16795),
        # the two extra images (amendment 2 of rules.txt)
        '2017sep': ('c4d_170918_084653', 'decam-678984-S15', 23.835792, -7.187553, ['decam-697271-S31', 'decam-587046-N10', 'decam-797876-N2', 'decam-493530-S2'], 58014.36641),
        '2018oct': ('c4d_181019_042521', 'decam-785020-N14', 25.215138, -6.550192, ['decam-698772-S22', 'decam-677391-S2', 'decam-590590-N21', 'decam-495356-N14'], 58410.18479)}
if __name__ == '__main__':
    fn = '/home/user/tess-moving-objects/review/s3/t3_pixels.json'; out = json.load(open(fn)) if os.path.exists(fn) else {}
    for k in sys.argv[1:]:
        out[k] = test(*JOBS[k]); print(k, json.dumps(out[k], indent=1), flush=True); json.dump(out, open(fn, 'w'), indent=1)
