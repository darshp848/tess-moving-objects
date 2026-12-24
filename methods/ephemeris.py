"""Sky positions (geocentre is close to TESS: under 1 arcsec per 0.0025 au at 35 au is 15 arcsec, so Earth's centre is used here) of a linked pair."""
import search, json, sys, numpy as np
from methods import forced, forced_test as ft
import link, ephem
from search import known


def earth_bary(jd):      # au, barycentric, geocentre
    k = known.eph(); return np.array([(k[0, 3].compute(t) + k[3, 399].compute(t)) / known.AU for t in np.atleast_1d(jd)])


def table(P, jds):
    D = P['D']; ob = earth_bary(jds); out = []
    for i, t in enumerate(jds):
        u = np.array([link.model(p, D.F, D.o0, D.t0, np.array([t]), ob[i:i + 1], link.PT[0], link.PP, link.MASS)[0] for p in P['orbits']]); ra, de = np.degrees(np.arctan2(u[:, 1], u[:, 0])) % 360, np.degrees(np.arcsin(u[:, 2])); out.append((t, np.median(ra), np.median(de), ra.std() * 3600 * np.cos(np.radians(de[0])), de.std() * 3600))
    return out


if __name__ == '__main__':
    from astropy.time import Time
    a = ft.peak((19, 1, 4), 72, 1900); o = json.load(open('methods/fields/s0073_1_3_slow.json')); b = min(o['fwd'], key=lambda h: np.hypot(h['x'] - 1918, h['y'] - 1537)); F = ft.field(73, 1, 3); F.tref = o['tref']
    P = forced.pair([forced.track(ft.field(19, 1, 4), a, (6., 1.)), forced.track(F, b, (6., 1.))]); f = P['fit']; print({k: round(f[k], 3) for k in ('prob', 'a', 'e', 'i', 'q', 'r', 'sigma_r')})
    lo, hi = link.PT[0] + 70, link.PT[-1] - 70; T = [t for t in Time(['2018-10-01', '2018-12-15', '2019-10-15', '2019-12-15', '2020-10-15', '2020-12-15', '2021-10-15', '2021-12-15', '2022-10-15', '2022-12-15', '2023-10-15', '2023-12-15', '2024-12-15', '2025-12-15', '2026-12-24']).jd if lo < t < hi]
    for t, ra, de, s1, s2 in table(P, T): print(Time(t, format='jd').iso[:10], f'RA {ra:.5f} Dec {de:.5f}  1 sigma {s1:.1f} x {s2:.1f} arcsec')
