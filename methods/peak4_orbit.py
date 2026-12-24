import search, json, sys, numpy as np
from astropy.time import Time
from methods import forced, forced_test as ft, ephemeris
from search import stack
import link
O = json.load(open('methods/fields/s0073_1_3_slow.json')); F73 = ft.field(73, 1, 3); F73.tref = O['tref']; F19 = ft.field(19, 1, 4); near = lambda L, x, y: min(L, key=lambda h: np.hypot(h['x'] - x, h['y'] - y))


def line(F, q, sigma):       # pixel path -> line track (same steps as forced.track)
    import ephem
    s = F.w.all_pix2world(q, 0); ra, de = s[len(s) // 2]; n = link.unit(ra, de); tb = F.t + 2457000.; ts = tb - ephem.tess(tb) @ n / link.C; f = link.frame_at(ra, de); y = link.plane(link.unit(s[:, 0], s[:, 1]), f); g = np.linspace(ts[0], ts[-1], link.NLINE)
    yg = np.stack([np.interp(g, ts, y[:, a]) for a in (0, 1)], 1); k = np.polyfit(g - g.mean(), yg, 1); w = f[2] + k[1] @ f[:2]; w /= np.linalg.norm(w)
    return dict(id='x', sector=F.meta['sector'], line=dict(start=ts[0], stop=ts[-1], ra=float(np.degrees(np.arctan2(w[1], w[0])) % 360), dec=float(np.degrees(np.arcsin(w[2]))), rate_ra=float(k[0][0] * link.AS), rate_dec=float(k[0][1] * link.AS), sigma_pos=sigma[0], sigma_rate=sigma[1]))


def three(x, y, x73, y73, sg=(5., .8), n=300):
    G = stack.Field('data/s0059_1_4', 'slow'); A = [forced.track(F19, near(ft.hits(19, 1, 4), x, y), sg), forced.track(F73, near(O['peaks']['fwd'], x73, y73), sg)]; P = forced.pair(A); Q = forced.paths(G, P); u = forced.unit(G, Q); z, _ = forced.zval(G, Q, u); k = z.argmax(); b = Q[k]; best = z[k]
    # small position search around the best path: the S59 position by itself
    for dx in np.arange(-2, 2.01, .25):
        for dy in np.arange(-2, 2.01, .25):
            v = forced.zval(G, (Q[k] + [dx, dy])[None], u)[0][0]
            if v > best: best, b = v, Q[k] + [dx, dy]
    P3 = forced.pair(A + [line(G, b, (8., 2.))], n=n); return P3, best, (b - Q[k])[0]


if __name__ == '__main__':
    jd = Time(['2010-10-15', '2012-10-15', '2013-10-15', '2014-10-15', '2015-10-15', '2016-10-15', '2017-10-15', '2018-10-15', '2019-10-15', '2019-12-15', '2020-01-15', '2020-10-15', '2020-12-15', '2021-10-15', '2021-12-15', '2022-10-15', '2022-12-15', '2023-10-15', '2023-12-15', '2024-10-15', '2024-12-15', '2025-10-15', '2025-12-15', '2026-12-24']).jd; jd = [t for t in jd if link.PT[0] + 70 < t < link.PT[-1] - 70]
    for nm, a in (('2010 WD81 (control)', (386, 1734, 1516, 1436)), ('PEAK 4', (72, 1900, 1918, 1537))):
        P, z, sh = three(*a); f = P['fit']; print(nm, P['verdict'], {k: round(f[k], 3) for k in ('chi2', 'dof', 'prob', 'a', 'e', 'i', 'q', 'r', 'sigma_r')}, 'S59 z at its own best place', round(float(z), 2), 'shift from the predicted path, px', sh)
        for t, ra, de, s1, s2 in ephemeris.table(P, jd): print('  ', Time(t, format='jd').iso[:10], f'{ra:.5f} {de:+.5f}  {s1:.1f} x {s2:.1f}"')
