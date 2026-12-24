"""Is the p4 orbit the same object as 2025 MT437? Places in 2025, when that object was observed."""
import sys, gzip, numpy as np
sys.path.insert(0, '/root/work/fu13'); import p4w, nbody
from search import orbit, known
f = p4w.orb('p4fin'); z = np.load('/root/work/kd/objects.npz'); D = np.load('/root/work/kd/states.npy', mmap_mode='r'); i = int(np.flatnonzero(z['name'] == '2025 MT437')[0]); print({k: str(z[k][i]) for k in ('name', 'H', 'a', 'e', 'ep', 'U', 'arc', 'ref')})
S = orbit.pack(f['fr'], nbody.draws(f, 100), np.zeros(1)); O = orbit.Orbits(S['bary'], S['jd'], 2458600, 2461300)
for t in (2460845, 2460850, 2460855, 2460860, 2460870, 2460880, 2458616):
    o = known.eph()[0, 3].compute(t) / known.AU + known.eph()[3, 399].compute(t) / known.AU; v, d, r = O.seen(t, o); ra, de = known.unit2sky(v); n = int(np.argmin(abs(z['tj'] - t))); Y = np.array(D[n][i], float); dt = t - z['tj'][n]; s = known.sun_state(t)[0][0]; q = Y[:3] + Y[3:] * dt - orbit.GM * Y[:3] / np.linalg.norm(Y[:3])**3 * dt**2 / 2; w = q + s - o; w = w - Y[3:] * np.linalg.norm(w) / orbit.C; R, E = known.unit2sky((w / np.linalg.norm(w))[:, None]); print(t, 'p4 %.4f %.4f (sd %.1f") r %.2f' % (ra[0], de[0], ra.std() * 3600, r[0]), 'MT437 %.4f %.4f r %.2f' % (R[0], E[0], np.linalg.norm(q)), 'difference E %.0f N %.0f arcsec' % ((R[0] - ra[0]) * np.cos(np.radians(de[0])) * 3600, (E[0] - de[0]) * 3600))
