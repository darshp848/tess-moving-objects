"""Pair 1 (S10 1-1, S37 1-1) with worker E's two DECam places of 1 and 2 March 2021 (results/followup/s0037_1_1_rules.txt on survey-e).
cd LINKER_WORKTREE; PYTHONPATH=tools/p python REPO/tools/h/pair1_ground.py"""
import numpy as np, itertools, third
from lite import link, ephem
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
L = EarthLocation.from_geodetic(-70.8065 * u.deg, -30.1691 * u.deg, 2207 * u.m); G = []
for iso, ra, de in (('2021-03-01T08:01:00', 189.34166, -30.44750), ('2021-03-02T06:36:13', 189.31271, -30.44725)):
    t = Time(iso, scale='utc'); g = L.get_gcrs_posvel(t)[0].xyz.to_value(u.au); G.append((t.tdb.jd, ra, de, g))
old = ephem.tess
def tess(t):                                                  # the ground times get the observatory's place, all others that of TESS
    t = np.atleast_1d(t); o = np.array(old(t), copy=True)
    for jd, *_, g in G:
        k = abs(t - jd) < 1e-6
        if k.any(): o[k] = ephem.earth(t[k]) + g
    return o
ephem.tess = tess; ground = dict(id='DECam', sector=1036, points=[[jd, ra, de, 0.5] for jd, ra, de, _ in G])
a, b = third.track('s0010_1_1', 'fast', 630, 773), third.track('s0037_1_1', 'fast', 1216, 995)
print('TESS errors, position arcsec and rate arcsec/day:', [(t['line']['sigma_pos'], t['line']['sigma_rate']) for t in (a, b)], '; DECam places 0.5 arcsec, exposure time taken from the file name')
def show(n, T): q = link.fit(T); print(n, link.verdict(q), {k: round(float(q[k]), 4) for k in ('chi2', 'dof', 'prob', 'r', 'sigma_r', 'a', 'e', 'i', 'q')}, flush=True); return q
show('S10 + S37', [a, b]); show('S37 + DECam', [ground, b]); show('S10 + DECam', [a, ground]); show('S10 + S37 + DECam', [a, ground, b])
r = np.random.default_rng(3); n = k = 0                       # chance: the DECam pair moved together inside E's 95% region (104 x 26 arcsec sigma)
for _ in range(300):
    d = r.uniform(-1, 1, 2) * [250, 65] / 3600; g = dict(ground, points=[[p[0], p[1] + d[0] / np.cos(np.radians(p[2])), p[2] + d[1], p[3]] for p in ground['points']]); n += 1; k += link.verdict(link.fit([a, g, b])) == 'LINK'
print(f'{k} of {n} DECam pairs with the same motion, moved at random by up to 250 x 65 arcsec, would also fit S10 + S37')
r = np.random.default_rng(4); n = k = 0
for _ in range(300):
    dx, dy = r.uniform(-250, 250), r.uniform(-60, 60); L2 = dict(a['line'], ra=a['line']['ra'] + dx * 21 / 3600 / np.cos(np.radians(a['line']['dec'])), dec=a['line']['dec'] + dy * 21 / 3600); n += 1; k += link.verdict(link.fit([dict(a, line=L2), ground, b])) == 'LINK'
print(f'{k} of {n} S10 peaks with the same motion, moved at random by up to 250 x 60 px, would also fit S37 + DECam')
