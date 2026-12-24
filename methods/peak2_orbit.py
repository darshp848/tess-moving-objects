import search, json, pickle, numpy as np
from astropy.time import Time
from methods import forced, forced_test as ft, ephemeris, linkall, peak2
from methods.peak4_orbit import line
from search import stack, known
import link
G = stack.Field('data/s0059_1_1', 'fast'); jd = Time(['2018-10-15', '2018-12-15', '2019-10-15', '2019-12-10', '2020-01-15', '2020-12-10', '2021-12-10', '2022-10-15', '2022-12-10', '2023-10-15', '2023-12-20', '2024-10-15', '2024-12-20', '2025-10-15', '2025-12-20', '2026-12-24']).jd


def three(P, G, base, sg=(5., .8)):
    Q = forced.paths(G, P); u = forced.unit(G, Q); z, _ = forced.zval(G, Q, u); k = z.argmax(); best, b = z[k], Q[k]
    for dx in np.arange(-1.5, 1.51, .25):
        for dy in np.arange(-1.5, 1.51, .25):
            v = forced.zval(G, (Q[k] + [dx, dy])[None], u)[0][0]
            if v > best: best, b = v, Q[k] + [dx, dy]
    return forced.pair(base + [line(G, b, sg)], n=400), best


if __name__ == '__main__':
    base = [forced.track(linkall.field(peak2.A), peak2.near(peak2.A, 848, 803), (5., .8)), forced.track(linkall.field(peak2.B), peak2.near(peak2.B, 418, 1790), (5., .8))]; P, z = three(forced.pair(base), G, base); f = P['fit']; print('PEAK 2, three sectors', P['verdict'], {k: round(f[k], 3) for k in ('chi2', 'dof', 'prob', 'a', 'e', 'i', 'q', 'r', 'sigma_r')}, 'S59 z', round(float(z), 2)); pickle.dump(dict(orbits=P['orbits'], F=P['D'].F, o0=P['D'].o0, t0=P['D'].t0), open('/home/user/runs/peak2_orbit.pkl', 'wb'))
    for t, ra, de, s1, s2 in ephemeris.table(P, jd): print('  ', Time(t, format='jd').iso[:10], f'{ra:.5f} {de:+.5f}  {s1:.1f} x {s2:.1f}"')
    p = P['orbits'][0]; D = P['D']; rho = 1 / p[4]; u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; print('bary state', (D.o0 + rho * u).tolist(), (rho * (p[2] * D.F[0] + p[3] * D.F[1]) + rho * p[5] * u).tolist(), 'JD at the object', D.t0 - rho / link.C)
    # catalogued objects near the track in the three sectors
    for s, c, k, x, y in ((19, 1, 2, 848, 803), (73, 1, 4, 418, 1790), (59, 1, 1, 622, 2007)):
        K = [(o['name'], o['V'], round(o['rate_px_day'], 1), round(float(np.hypot(o['x'] - x, o['y'] - y)))) for o in known.load_known(s, c, k) if np.hypot(o['x'] - x, o['y'] - y) < 150 and o['rate_px_day'] < 14]; print('catalogue within 150 px and under 14 px/day in S', s, c, k, K[:6])
