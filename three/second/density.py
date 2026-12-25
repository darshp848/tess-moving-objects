"""Reviewer: how many peaks per square arcsec does a chip hold at S/N >= t (all sources, fixed ones included)?
Gives an upper limit for a chance hit inside a small predicted region. Usage: python density.py SCRATCH"""
import sys, json, os, numpy as np, sep
from scipy.ndimage import gaussian_filter, maximum_filter
import measure2 as M
S = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(HERE + '/list.json')); R = {r['name']: r for r in json.load(open(HERE + '/measured.json'))}
out = []
for e in L:
    if e['name'].startswith('c4d_140808') and '053146' not in e['name']: continue
    d, bad, w, tmid, ex, how, red = M.load(e); d = np.ascontiguousarray(d, dtype=np.float32)
    im = d - sep.Background(d, mask=bad, bw=96, bh=96).back()
    r = R[e['name']]; sc = r['pixel_scale_arcsec']; sig = r['star_fwhm_arcsec'] / 2.3548 / sc
    mf = gaussian_filter(np.where(bad, 0, im).astype(float), sig)
    good = ~bad; med = np.median(mf[good][::7]); noise = 1.4826 * np.median(abs(mf[good][::7] - med)); sn = (mf - med) / noise
    pk = (sn == maximum_filter(sn, 5)) & good
    area = good.sum() * sc * sc
    row = dict(image=e['name'], area_arcsec2=round(float(area)), **{'per_arcsec2_sn%g' % t: round(float((pk & (sn >= t)).sum() / area), 6) for t in (3.5, 5, 7)})
    out.append(row); print(row, flush=True)
json.dump(out, open(HERE + '/density.json', 'w'), indent=1)
