"""Where does an orbit from ground images put the object at the mid time of a peak? State: barycentric ICRF, au and au/day, at MJD TDB."""
import sys, json, numpy as np, lite
from lite import link, ephem


def test(name, state, mjd, field, mode, px):
    J = lite.collect()[field, mode]['json']; h = min((h for h in J['peaks']['fwd']), key=lambda h: np.hypot(h['x'] - px[0], h['y'] - px[1])); L = lite.Lite(J, mode); T = L.track(h)['line']; tm = (T['start'] + T['stop']) / 2; x, v = np.array(state[:3], float), np.array(state[3:], float); jd = mjd + 2400000.5; t0 = float(np.round(jd - link.PT[0]) + link.PT[0])
    k = int(round(t0 - link.PT[0])); a = lambda x: sum(link.GM * m * (link.PP[k, j] - x) / np.linalg.norm(link.PP[k, j] - x)**3 for j, m in enumerate(link.MASS)); d = t0 - jd; x = x + v * d + a(x) * d * d / 2; v = v + a(x) * d
    r = []
    f = link.frame_at(T['ra'], T['dec']); g = np.linspace(T['start'], T['stop'], link.NLINE)       # the track is a least-squares line through a curved path: reduce the orbit in the same way
    for t in g:
        o = ephem.tess([t])[0]; lt = 0.
        for _ in range(4): X = link.propagate(x, v, t0, np.array([t - lt]), link.PT[0], link.PP, link.MASS)[0, :3]; D = X - o; lt = np.linalg.norm(D) / link.C
        u = D / np.linalg.norm(D); r.append((u @ f[0] / (u @ f[2]), u @ f[1] / (u @ f[2])))
    q = np.polyfit(g - g.mean(), np.array(r) * link.AS, 1); dx, dy = -q[1]; w = q[0]
    print(f"{name}: peak {field} {mode} ({h['x']:.1f}, {h['y']:.1f}) z {h['z']:.1f}; peak minus orbit {dx:+.1f}, {dy:+.1f} arcsec (1 px = 21); motion, arcsec/day: peak {T['rate_ra']:.1f} {T['rate_dec']:.1f}, orbit {w[0]:.1f} {w[1]:.1f}")


if __name__ == '__main__':
    g = json.loads(lite.git('show', 'origin/fable-followup-2:results/followup/s0013_1_3_869_1928_fit_G.json')); p2 = [8.856585743, -22.029377702, -19.093317759, 0.00336277358, 0.00072529057, 0.00024092323]
    for f, a, b in (('s0013_1_3', (868.5, 1928.2), (994.7, 1995.3)), ('s0027_1_4', (740.1, 1969.5), (819.6, 1979.6))): test('p1', g['state'], g['epoch_mjd_tdb'], f, 'slow', a); test('p2', p2, 58668., f, 'slow', b)
