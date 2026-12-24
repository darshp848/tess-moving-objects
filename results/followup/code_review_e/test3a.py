"""Claim 3a follow-up: is the S/N 9 source in the ellipse there on other nights? And how many single-night star-like sources do shifted ellipses hold?"""
import sys, json, os, numpy as np; sys.path.insert(0, '/root/work/rev'); import dec, test13 as T
from scipy.ndimage import maximum_filter
p = T.P3['c4d_191005_012548']; im = dec.Im('ls-dr10', 'decam-900655-S14'); ra, de = p['ra'], p['dec']; c = np.cos(np.radians(de))
L = dec.exposures(286.4538, -39.4299); print('exposures listed at the source place:', len(L), sorted((i, b) for i, (y, cc, b) in L.items()), flush=True)
O = []
for pref in ('i', 'z', 'r', 'g'):
    for i, (y, cc, b) in sorted(L.items()):
        if b != pref or i[4:10] == '191005' or len(O) >= 5: continue
        try:
            o = dec.Im(y, cc); x, yy = o.xy(286.4538, -39.4299)
            if not (60 < x < o.a.shape[1] - 60 and 60 < yy < o.a.shape[0] - 60): continue
            o.tie(x, yy); m = o.measure(286.4538, -39.4299, 0.6); O.append((i, b, o)); print('  other night', i, b, 'S/N at the source place: peak %.1f, at %.1f; depth %.2f' % (m['sn_peak'], m['sn_at'], m['depth5']), flush=True)
        except Exception as e: print('  ', i, b, 'error', str(e)[:80], flush=True)
def fixed(r_, d_):
    v = []
    for i, b, o in O:
        try:
            m = o.measure(r_, d_, 0.6)
            if m['on']: v.append(m['sn_peak'])
        except Exception: pass
    return max(v) if v else np.nan, len(v)
# the source itself, on this image
m = im.measure(286.4538, -39.4299, 0.8); print('source on 2019-10-05:', {k: (round(float(v), 5) if isinstance(v, (float, np.floating)) else v) for k, v in m.items() if k in ('sn_peak', 'sn_flux', 'ra', 'dec', 'width_ratio', 'mag', 'depth5', 'x', 'y')}, flush=True)
# shifted ellipses: same search, then other-night test for each peak >= 5
cov = np.array(p['cov']); rng = np.random.default_rng(11); n_single = 0; tried = 0; allp = 0
import io, contextlib
while tried < 50:
    a = rng.uniform(0, 2 * np.pi); d = rng.uniform(60, 250); ra0 = ra + d * np.cos(a) / 3600 / c; de0 = de + d * np.sin(a) / 3600
    with contextlib.redirect_stdout(io.StringIO()): q = T.ell_search(im, ra0, de0, cov, '')
    if q is None or q[1] < 0.95: continue
    tried += 1; k = 0
    for o in q[0]:
        if o['sn'] >= 5 and 0.7 < o['width'] < 1.3:
            allp += 1; f, nv = fixed(o['ra'], o['dec'])
            if nv >= 2 and f < 3.5: k += 1; print('   shifted ellipse %d: single-night source S/N %.1f mag %.2f at %.5f %.5f (other nights at most %.1f on %d images)' % (tried, o['sn'], o['mag'], o['ra'], o['dec'], f, nv), flush=True)
    n_single += k > 0
print('shifted full ellipses: %d; star-like peaks >= 5 in them: %d; ellipses with at least one single-night star-like source: %d' % (tried, allp, n_single)); f, nv = fixed(m['ra'], m['dec']); print('the source: other nights at most %.1f on %d images' % (f, nv))
