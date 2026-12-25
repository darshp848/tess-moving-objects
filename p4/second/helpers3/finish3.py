"""Apply the fixed rules to the third list. Writes measured3.json, tables.txt."""
import sys, os, json, glob
import numpy as np
import measure3 as M
from measure3 import *
B = os.path.dirname(os.path.abspath(__file__)); M.S = B
res = json.load(open(B + '/measured.json')); L = {e['id']: e for e in json.load(open(B + '/list.json'))}; O = {}
for f in glob.glob(B + '/others3_*.json'): O.update({m['id']: m for m in json.load(open(f))})
res = [r for r in res if r['id'] in O or not r.get('sources')] if len(sys.argv) > 2 else res; mem = {}
def sepas(a, d, b, e): return np.hypot((a - b) * np.cos(np.radians(d)), d - e) * 3600
def image(r):
    if r['name'] not in mem:
        d, bad = M.load(L[r['id']])[:2]; d = np.ascontiguousarray(d, dtype=np.float32); bk = sep.Background(d, mask=bad, bw=96, bh=96); im = d - bk.back(); im[bad] = np.nan; mem[r['name']] = (im, bad)
    return mem[r['name']]
def sharp(im, x, y):  # brightest pixel minus the mean of its 8 neighbours, over the brightest pixel
    xi, yi = int(round(x)), int(round(y)); s = im[yi - 2:yi + 3, xi - 2:xi + 3]
    if s.shape != (5, 5) or not np.isfinite(s).any(): return None
    i, j = np.unravel_index(np.nanargmax(s), s.shape); yy, xx = yi - 2 + i, xi - 2 + j; n = im[yy - 1:yy + 2, xx - 1:xx + 2]; return float((n[1, 1] - (np.nansum(n) - n[1, 1]) / 8) / n[1, 1])
def copies(r, s):   # same as extra.py, for sources below S/N 8
    im, bad = image(r); sig = r['star_fwhm_arcsec'] / 2.3548 / r['pixel_scale_arcsec']; rng = np.random.default_rng(777); amp = s['amp']; h = 450; y0, x0 = int(s['y']), int(s['x']); ya, xa = max(0, y0 - h), max(0, x0 - h)
    c = im[ya:y0 + h, xa:x0 + h].astype(float); cb = ~np.isfinite(c); mf = gaussian_filter(np.where(cb, 0, c), sig); md = np.median(mf[~cb]); no = 1.4826 * np.median(abs(mf[~cb] - md)); S_ = (mf - md) / no; h2 = int(np.ceil(3 * sig)) + 2; W, R, SH = [], [], []
    for t in range(20000):
        if len(W) >= 300: break
        qx, qy = rng.uniform(h2 + 8, c.shape[1] - h2 - 9), rng.uniform(h2 + 8, c.shape[0] - h2 - 9); ix, iy = int(round(qx)), int(round(qy)); g = (slice(iy - h2, iy + h2 + 1), slice(ix - h2, ix + h2 + 1))
        if abs(S_[g]).max() > 3 or cb[g].any(): continue
        Y, X = np.mgrid[g]; sub = c[iy - h2 - 6:iy + h2 + 7, ix - h2 - 6:ix + h2 + 7].copy()
        if sub.shape != (2 * h2 + 13,) * 2: continue
        sub[6:-6, 6:-6] += rng.poisson(np.clip(amp * np.exp(-((X - qx) ** 2 + (Y - qy) ** 2) / (2 * sig ** 2)), 0, None)); sm = gaussian_filter(np.nan_to_num(sub), sig); c0 = sm.shape[0] // 2; w_ = sm[c0 - 2:c0 + 3, c0 - 2:c0 + 3]; i, j = np.unravel_index(np.argmax(w_), w_.shape)
        r1 = M.gfit(sub, c0 - 2 + j, c0 - 2 + i, sig); f = M.gfit(sub, r1['x'], r1['y'], sig, free=True) if r1 else None
        if f: W.append(f['sig'] / sig); R.append(f['ratio'])
    return dict(n_copies=len(W), width_95=[round(float(v), 2) for v in np.percentile(W, [2.5, 97.5])], ratio_95=[round(float(v), 2) for v in np.percentile(R, [2.5, 97.5])])
for r in res:
    if not r.get('sources'): continue
    m = O[r['id']]; im, bad = image(r); g, _ = M.gaia_for(*r['place']); dt = Time(r['utc_mid']).jyear - 2016; gd = g[:, 1] + g[:, 3] * dt / 3.6e6; ga = g[:, 0] + g[:, 2] * dt / 3.6e6 / np.cos(np.radians(g[:, 1]))
    nominal_star = float(1 - np.mean([np.exp(-1 / (2 * (r['star_fwhm_arcsec'] / 2.3548 / r['pixel_scale_arcsec']) ** 2)), np.exp(-2 / (2 * (r['star_fwhm_arcsec'] / 2.3548 / r['pixel_scale_arcsec']) ** 2))]))
    for k, s in enumerate(r['sources']):
        if s['sn'] < 5: s.update(accepted=False, reason='S/N below 5'); continue
        yy, xx = np.ogrid[:bad.shape[0], :bad.shape[1]]; y0, x0 = int(s['y']), int(s['x']); w = bad[max(0, y0 - 6):y0 + 7, max(0, x0 - 6):x0 + 7]; Y, X = np.mgrid[max(0, y0 - 6):max(0, y0 - 6) + w.shape[0], max(0, x0 - 6):max(0, x0 - 6) + w.shape[1]]; nb = int(w[np.hypot(X - s['x'], Y - s['y']) <= 4].sum())
        dm = [z for z in m['probes'] if 'error' not in z and k < len(z['src']) and z['src'][k]]; mag = s['mag_gaiaG_scale'] or 99
        s['other_nights'] = [dict(name=z['name'], band=z['band'], sec=z['sec'], utc_mid=z['utc_mid'], sn_1p0=z['src'][k]['sn_1p0'], bad_1p0=z['src'][k]['bad'], peaks_2arcsec=z['src'][k]['peaks'], limit_5=z['limit_5'], deep_enough=z['limit_5'] >= mag, gaia_n=z['gaia_n']) for z in dm]
        ls = [dict(c, sep=round(float(sepas(s['ra'], s['dec'], c['ra'], c['dec'])), 2)) for c in m['ls']] if isinstance(m['ls'], list) else []; s['legacy_dr10_2arcsec'] = sorted([c for c in ls if c['sep'] <= 2], key=lambda c: c['sep'])
        s['panstarrs_dr2_2arcsec'] = [dict(c, sep=round(float(sepas(s['ra'], s['dec'], c['ra'], c['dec'])), 2)) for c in m['ps1'] if 'ra' in c and sepas(s['ra'], s['dec'], c['ra'], c['dec']) <= 2]
        gs = sepas(s['ra'], s['dec'], ga, gd); j = int(np.argmin(gs)); why = []; w_, q = s['width_rel_stars'], s['axis_ratio']
        det = [z for z in s['other_nights'] if z['sn_1p0'] >= 3.5]; cl = {z['utc_mid'][:10] for z in s['other_nights'] if z['deep_enough'] and z['sn_1p0'] < 3.5 and z['bad_1p0'] == 0}
        if det: why.append('there on %d other night(s), highest S/N %.1f' % (len(det), max(z['sn_1p0'] for z in det)))
        if len(cl) < 2: why.append('fewer than two deep enough empty nights')
        if gs[j] < 1: why.append('Gaia star at %.2f arcsec, G %.1f' % (gs[j], g[j, 4]))
        fx = [c for c in s['legacy_dr10_2arcsec'] if min([c[b] for b in 'grz' if b in c] or [99]) < mag + 2.5]
        if fx: why.append('fixed Legacy DR10 source at %.2f arcsec (r %s)' % (fx[0]['sep'], fx[0].get('r')))
        ok = .7 <= w_ <= 1.4 and q < 1.6
        if not ok and s['sn'] < 8 and not why:
            s['checks_copies'] = copies(r, s); c = s['checks_copies']; ok = c['width_95'][0] <= w_ <= c['width_95'][1] and c['ratio_95'][0] <= q <= c['ratio_95'][1]; s['shape_rule'] = 'planted copies'
        if not ok: why.append('shape: width %.2f, ratio %.2f' % (w_, q))
        if nb: why.append('%d flagged or saturated pixels within 4 px' % nb)
        sh = sharp(im, s['x'], s['y']); s['sharpness'] = None if sh is None else round(sh, 2); s['sharpness_star_model'] = round(nominal_star, 2)
        ed = min(s['x'], s['y'], bad.shape[1] - 1 - s['x'], bad.shape[0] - 1 - s['y']); s['edge_px'] = round(float(ed), 1)
        if r['gaia_n'] < 15: why.append('fewer than 15 Gaia stars')
        s['accepted'] = not why; s['reason'] = '; '.join(why) if why else 'all rules hold'
json.dump(res, open(B + '/../measured3.json', 'w'), indent=1)
for r in res:
    for k, s in enumerate(r.get('sources', [])):
        if s['accepted'] or (s['sn'] >= 5 and not s['reason'].startswith('there on')): print(r['id'], r['name'], s['ra'], s['dec'], 'err', s['err_total_arcsec'], 'sn', s['sn'], 'mag', s['mag_gaiaG_scale'], 'w', s['width_rel_stars'], s['axis_ratio'], 'xy', s['x'], s['y'], s['accepted'], s['reason'], '| nights', [(z['utc_mid'][:10], z['band'], z['sn_1p0'], z['limit_5'], z['peaks_2arcsec']) for z in s['other_nights']], 'ls', s['legacy_dr10_2arcsec'], 'ps1', [(c['cat'], c['sep'], c['n'], c['mags']) for c in s['panstarrs_dr2_2arcsec']], 'sharp', s['sharpness'], s['sharpness_star_model'], s.get('checks_copies'))
