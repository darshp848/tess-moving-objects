"""Unused-image tests for claims 1 and 3 (rules in review_e_rules.txt)."""
import sys, json, numpy as np; sys.path.insert(0, '/root/work/rev'); import dec
from scipy.ndimage import maximum_filter
def ell_search(im, ra, de, cov, label, nsig2=5.99, add=0.2, shifts=0):
    cov = np.array(cov) + add**2 * np.eye(2); Ci = np.linalg.inv(cov); x, y = im.xy(ra, de); ny, nx = im.a.shape; print(label, im.name, 'mjd %.5f' % im.mjd, 'band', im.band, 'place at pixel x %.1f y %.1f of %d x %d' % (x, y, nx, ny), flush=True)
    t = im.tie(min(max(x, 300), nx - 300), min(max(y, 300), ny - 300)); print('   tie E %.2f N %.2f, %d stars, star sigma %.2f px' % (t[0], t[1], t[3], t[2]))
    off = getattr(im, 'off', (0, 0)); c = np.cos(np.radians(de)); res = []
    def run(dE0, dN0, verbose):
        ra0 = ra + dE0 / 3600 / c; de0 = de + dN0 / 3600; x0, y0 = im.xy(ra0 + off[0] / 3600 / c, de0 + off[1] / 3600); half = int(3.5 * np.sqrt(max(np.linalg.eigvalsh(cov))) / 0.2626) + 30
        if not (-half < x0 < nx + half and -half < y0 < ny + half): return None
        xc = min(max(x0, half + 1), nx - half - 2); yc = min(max(y0, half + 1), ny - half - 2); M, bx, by, bad, b, sd = im.sn(xc, yc, half); iy, ix = np.indices(M.shape); rr, dd = im.w.all_pix2world(ix + bx, iy + by, 0); dE = (rr - ra0) * c * 3600 - off[0]; dN = (dd - de0) * 3600 - off[1]
        chi = Ci[0, 0] * dE**2 + 2 * Ci[0, 1] * dE * dN + Ci[1, 1] * dN**2; edge = (ix + bx < 8) | (ix + bx > nx - 9) | (iy + by < 8) | (iy + by > ny - 9); inside = (chi < nsig2); frac_on = inside.sum() / (np.pi * np.sqrt(np.linalg.det(cov) * nsig2**2) / 0.2626**2); good = inside & ~bad & ~edge
        pk = np.argwhere((M == maximum_filter(M, 5)) & good & (M >= 3.5)); out = []
        for py, px in pk:
            r = dec.gfit(b, px, py); wr = abs(r[0][4]) / im.sig if r else np.nan; r2 = dec.gfit(b, px, py, sig=im.sig); mag = im.zp - 2.5 * np.log10(r2[0][0] * 2 * np.pi * im.sig**2) if r2 and r2[0][0] > 0 else np.nan
            out.append(dict(sn=float(M[py, px]), dE=float(dE[py, px]), dN=float(dN[py, px]), chi2=float(chi[py, px]), width=float(wr), mag=float(mag), ra=float(rr[py, px]) - off[0] / 3600 / c, dec=float(dd[py, px]) - off[1] / 3600))
        depth = im.zp - 2.5 * np.log10(5 * sd * 4 * np.pi * im.sig**2)
        if verbose: print('   share of the ellipse on the chip %.2f, masked share %.2f, 5-sigma depth %.2f (header zero point), peaks >= 3.5:' % (min(frac_on, 1), float(bad[inside].mean()) if inside.any() else 1, depth), flush=True); [print('     ', {k: round(v, 5 if k in ('ra', 'dec') else 2) for k, v in o.items()}) for o in sorted(out, key=lambda o: -o['sn'])]
        return out, frac_on
    r = run(0, 0, True)
    if shifts and r:
        rng = np.random.default_rng(5); n = 0; tried = 0
        for _ in range(shifts * 3):
            if tried >= shifts: break
            a = rng.uniform(0, 2 * np.pi); d = rng.uniform(60, 250); q = run(d * np.cos(a), d * np.sin(a), False)
            if q is None or q[1] < 0.95: continue
            tried += 1; n += any(o['sn'] >= 5 and 0.7 < o['width'] < 1.3 for o in q[0])
        print('   shifted ellipses fully on the chip: %d; with a star-like peak S/N >= 5 (fixed stars included): %d' % (tried, n), flush=True)
    return r
P3 = {p['im']: p for p in json.load(open('/root/work/rev/pred13_p3.json'))['p3']}; P1 = {p['im']: p for p in json.load(open('/root/work/rev/pred13_p1.json'))['p1']}
for what in sys.argv[1:]:
    try:
        if what == 'p1':
            p = P1['c4d_240627_082155']; im = dec.Im('ls-dr11', 'decam-1306330-N25'); r = ell_search(im, p['ra'], p['dec'], np.eye(2) * 0.3**2, 'CLAIM 1 2024-06-27 z (search radius 0.73 arcsec; rule uses 0.6)', add=0.0)
            m = im.measure(p['ra'], p['dec'], 0.6); print('   measure:', {k: (round(v, 5) if isinstance(v, float) else v) for k, v in m.items()}); o, nl = dec.others(p['ra'], p['dec'], '240627', 4); print('   other nights (of %d):' % nl, o, flush=True)
        if what == '3a': p = P3['c4d_191005_012548']; im = dec.Im('ls-dr10', 'decam-900655-S14'); ell_search(im, p['ra'], p['dec'], p['cov'], 'CLAIM 3a 2019-10-05 i', shifts=50)
        if what == '3b': p = P3['c4d_190517_072730']; im = dec.Im('ls-dr11', 'decam-859064-N21'); ell_search(im, p['ra'], p['dec'], p['cov'], 'CLAIM 3b 2019-05-17 z')
    except Exception as e:
        import traceback; traceback.print_exc()
