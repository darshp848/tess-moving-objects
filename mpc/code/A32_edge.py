"""Do Gaia stars near the long sides of the chips sit off the tie? Mean x residual (pixels) against the distance from the side."""
from A32_measure import *
A = []
for im, c, *_ in T:
    s = Chip(c); w = s.width
    for k in range(len(s.px)):
        d = min(s.px[k], s.nx - 1 - s.px[k]); sg = 1 if s.px[k] < s.nx / 2 else -1
        if not 13 < d < 120 or not 16 < s.gg[k] < 20 or not 12 < s.py[k] < s.ny - 12: continue
        q = np.hypot(s.px - s.px[k], s.py - s.py[k]); q[k] = 99
        if q.min() < 12: continue
        f = s.fit(s.px[k], s.py[k])
        if not f or f['flux'] < 25 * f['ef'] or s.a[int(round(f['y'])), int(round(f['x']))] > s.sat: continue
        r, e, *_a = s.sky_of(f['x'], f['y']); u, v = s.w.all_world2pix(s.gra[k] , s.gde[k], 0); p, z = s.pix_of(s.gra[k], s.gde[k]); A.append((float(d), sg * (f['x'] - p) * s.scale, (f['y'] - z) * s.scale, c == 'decam-742574-S15', sg))
A = np.array(A); np.save('edge.npy', A)
for lo, hi in ((13, 20), (20, 28), (28, 40), (40, 60), (60, 120)):
    k = (A[:, 0] >= lo) & (A[:, 0] < hi); print(lo, hi, 'n', k.sum(), 'toward chip middle %.3f +- %.3f arcsec, along the side %.3f' % (np.median(A[k, 1]), mad(A[k, 1]) / max(k.sum(), 1)**.5, np.median(A[k, 2])))
print(A[(A[:, 3] == 1) & (A[:, 0] < 40)].round(3))
