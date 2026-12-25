"""Reviewer, C44: how many unlinked tracklets (the session's table of the MPC isolated tracklet file, per tracklet and night) lie near the Euclid tracklet in
place, date and motion? Motion in the table is arcsec/day (vx east, vy north). c44itf.py S_DIR"""
import sys, numpy as np
Z = np.load(sys.argv[1] + '/known/itf_all.npz', allow_pickle=True); t, ra, de, vx, vy, key, n, dtt, mag = [Z[k] for k in ('t', 'ra', 'dec', 'vx', 'vy', 'key', 'n', 'dt', 'mag')]
e = np.array([k.startswith('ELC000Q') for k in key]); print('rows of ELC000Q:', [(key[i], round(t[i] - 2400000.5, 3), round(ra[i], 4), round(de[i], 4), round(vx[i], 1), round(vy[i], 1), int(n[i]), round(dtt[i], 3), round(mag[i], 2)) for i in np.where(e)[0]])
i0 = np.where(e)[0][0]; r0, d0, t0, v0 = ra[i0], de[i0], t[i0], (vx[i0], vy[i0]); c = np.cos(np.radians(d0)); sep = np.hypot(((ra - r0 + 180) % 360 - 180) * c, de - d0); st = np.array([k[7:10] for k in key])
print('station of these rows:', set(st[e]), '; all tracklets of that station in the file:', int((st == st[i0]).sum()))
for rad, days in ((3., 30), (3., 365), (10., 30)):
    m = (sep < rad) & (abs(t - t0) < days) & ~e; dv = np.hypot(vx[m] - v0[0], vy[m] - v0[1]); print('within %g deg and %d days: %d other tracklets (%.1f per square degree); motion within 24 arcsec/day (1 arcsec/hour) of the Euclid one: %d; within 72: %d; median speed %.0f arcsec/day; stations %s' % (rad, days, m.sum(), m.sum() / (np.pi * rad**2), (dv < 24).sum(), (dv < 72).sum(), np.median(np.hypot(vx[m], vy[m])) if m.sum() else 0, dict(zip(*np.unique(st[m], return_counts=True))) if m.sum() < 5000 else 'many'))
m = (abs(t - t0) < 3) & (st == st[i0]) & ~e; print('other tracklets of the same station within 3 days, any place:', int(m.sum()), '; within 1 deg:', int((m & (sep < 1)).sum()))
all_v = np.hypot(vx - v0[0], vy - v0[1]); print('share of all 2.5 million tracklets with motion within 24 arcsec/day of the Euclid one: %.5f; within 72: %.5f' % ((all_v < 24).mean(), (all_v < 72).mean()))
