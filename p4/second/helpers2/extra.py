"""Rule checks measure2 does not print: flagged pixels within 4 px, edge distance, the free-fit limits from planted copies
(same chip, same amplitude, same free Gaussian fit), and where the highest S/N pixel of a region lies. Writes extra.json."""
import sys, os, json
import numpy as np
import measure2_wide as M
from measure2_wide import *
B = os.path.dirname(os.path.abspath(__file__)); M.S = B
res = json.load(open(B + '/measured.json')); L = {e['id']: e for e in json.load(open(B + '/list.json'))}; out = {}; mem = {}
for r in [z for z in res if z['kind']=='viewer']:
    if 'star_fwhm_arcsec' not in r or r['star_fwhm_arcsec'] is None: continue
    e = L[r['id']]
    if e['name'] not in mem:
        d, bad = M.load(e)[:2]; d = np.ascontiguousarray(d, dtype=np.float32); bk = sep.Background(d, mask=bad, bw=96, bh=96); mem[e['name']] = (d - bk.back(), bad)
    im, bad = mem[e['name']]; sig = r['star_fwhm_arcsec'] / 2.3548 / r['pixel_scale_arcsec']
    q = M.run(dict(e, probe_only=True, keep_map=True))['_map']; sn, rr = q['sn'], q['rr']
    k = np.unravel_index(np.argmax(np.where(rr <= 10, sn, -99)), sn.shape); w = sn[max(0, k[0] - 8):k[0] + 9, max(0, k[1] - 8):k[1] + 9]
    o = dict(max_pixel_dist_arcsec=round(float(rr[k]), 2), max_sn=round(float(sn[k]), 2), local_max=bool(sn[k] == sn[max(0, k[0] - 2):k[0] + 3, max(0, k[1] - 2):k[1] + 3].max()), highest_within_8px=round(float(w.max()), 1), src=[])
    # highest true peak in the region at any S/N
    pk = (sn == maximum_filter(sn, 5)) & (rr <= 10); o['highest_true_peak_sn'] = round(float(sn[pk].max()), 2) if pk.any() else None
    for s in r['sources']:
        if s['sn'] < 5: continue
        yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]; near = np.hypot(xx - s['x'], yy - s['y']) <= 4
        a = dict(x=s['x'], y=s['y'], sn=s['sn'], flagged_within_4px=int(bad[near].sum()), edge_px=round(float(min(s['x'], s['y'], im.shape[1] - 1 - s['x'], im.shape[0] - 1 - s['y'])), 1))
        if s['sn'] < 8:
            rng = np.random.default_rng(777); imn = im.copy(); imn[bad] = np.nan; amp = M.gfit(imn, s['x'], s['y'], sig)['amp']; h = 450
            y0, x0 = int(s['y']), int(s['x']); ya, xa = max(0, y0 - h), max(0, x0 - h); c = imn[ya:y0 + h, xa:x0 + h].astype(float); cb = ~np.isfinite(c)
            mf = gaussian_filter(np.where(cb, 0, c), sig); md = np.median(mf[~cb]); no = 1.4826 * np.median(abs(mf[~cb] - md)); S_ = (mf - md) / no
            h2 = int(np.ceil(3 * sig)) + 2; W, R, SN = [], [], []
            for t in range(20000):
                if len(W) >= 300: break
                qx, qy = rng.uniform(h2 + 8, c.shape[1] - h2 - 9), rng.uniform(h2 + 8, c.shape[0] - h2 - 9); ix, iy = int(round(qx)), int(round(qy))
                g = (slice(iy - h2, iy + h2 + 1), slice(ix - h2, ix + h2 + 1))
                if abs(S_[g]).max() > 3 or cb[g].any(): continue
                Y, X = np.mgrid[g]; G = (slice(iy - h2 - 6, iy + h2 + 7), slice(ix - h2 - 6, ix + h2 + 7)); sub = c[G].copy()
                if sub.shape != (2 * h2 + 13,) * 2: continue
                sub[6:-6, 6:-6] += rng.poisson(np.clip(amp * np.exp(-((X - qx) ** 2 + (Y - qy) ** 2) / (2 * sig ** 2)), 0, None))
                sm = gaussian_filter(np.nan_to_num(sub), sig); c0 = sm.shape[0] // 2; w_ = sm[c0 - 2:c0 + 3, c0 - 2:c0 + 3]; i, j = np.unravel_index(np.argmax(w_), w_.shape)
                r1 = M.gfit(sub, c0 - 2 + j, c0 - 2 + i, sig)
                f = M.gfit(sub, r1['x'], r1['y'], sig, free=True) if r1 else None
                if f: W.append(f['sig'] / sig); R.append(f['ratio']); SN.append((w_.max() - md) / no)
            a.update(n_copies=len(W), copies_sn_median=round(float(np.median(SN)), 2), width_95=[round(float(v), 2) for v in np.percentile(W, [2.5, 97.5])], ratio_95=[round(float(v), 2) for v in np.percentile(R, [2.5, 97.5])], ratio_p95=round(float(np.percentile(R, 95)), 2), frac_ratio_above=round(float(np.mean(np.array(R) >= s['axis_ratio'])), 3))
        o['src'].append(a)
    out[r['id']] = o; print(r['id'], o, flush=True)
json.dump(out, open(B + '/extra.json', 'w'), indent=1)
