"""Zero point of each tested exposure from Legacy Surveys DR10 stars on the same chip (same smoothing as the source measure).
Adds mag_cal, depth5_cal to the result files. python zpcal.py result.json [...]"""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import dF
def zp(ccd, layer, ra, de, band):
    c = dF.cut(ccd, layer, ra, de, 700); cat = dF.catalog(ra, de, 700 * .263 / 3600)
    if c is None or cat is None: return np.nan, 0, c
    j = 'griz'.index(band) + 3; S = np.array([(q[0], q[1], q[j]) for q in cat if q[2] == 'PSF' and np.isfinite(q[j]) and 16.5 < q[j] < 21.]); k = np.cos(np.radians(de)); v = []
    for a, b in dF.peaks(c, 30):
        if c['sn'][a, b] > 2000 or not len(S): continue
        d = np.hypot((S[:, 0] - c['ra'][a, b]) * k, S[:, 1] - c['dec'][a, b]) * 3600; i = d.argmin()
        if d[i] < .5: v.append(S[i, 2] + 2.5 * np.log10(c['sn'][a, b] * c['sd'] * 4 * np.pi * c['sg']**2))
    return (float(np.median(v)) if len(v) >= 4 else np.nan), len(v), c
for fn in sys.argv[1:]:
    R = json.load(open(fn))
    for r in R:
        if 'ccd' not in r or 'depth5' not in r: continue
        z, n, c = zp(r['ccd'], 'ls-dr10', r['pred'][0], r['pred'][1], r['filt']); r['zp_cal'] = z; r['zp_stars'] = n; r['zp_header'] = float(c['zp']) if c is not None else None; c = dF.cut(r['ccd'], 'ls-dr10', r['pred'][0], r['pred'][1], r['half_px'])      # the cutout the S/N values came from
        r['depth5_cal'] = round(float(z - 2.5 * np.log10(5 * c['sd'] * 4 * np.pi * c['sg']**2)), 2) if np.isfinite(z) else None
        for s in r.get('in_ellipse_all', []) + r.get('pass', []): s['mag_cal'] = round(float(z - 2.5 * np.log10(s['sn'] * c['sd'] * 4 * np.pi * c['sg']**2)), 2) if np.isfinite(z) else None
        print(r['image'], r['filt'], 'zp from %d stars %.3f, header %s, depth5 %s' % (n, z, r['zp_header'], r['depth5_cal']), [(s['sn'], s['mag_cal'], s['chi2']) for s in r.get('pass', [])], [(s['sn'], s['mag_cal'], s['catalog_sep']) for s in r.get('in_ellipse_all', [])], flush=True)
    json.dump(R, open(fn, 'w'), indent=1)
