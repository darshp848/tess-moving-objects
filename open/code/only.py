"""Orbit from the ground places alone, compared with the TESS track: place and speed at mid-sector. only.py NO OBS.json"""
import sys, json, numpy as np, cloud, orbfit
from search import known, orbit
for a in range(1, len(sys.argv), 2):
    no, of = sys.argv[a:a+2]; O = [tuple(o) for o in json.load(open(of))]; C = cloud.Cloud(no, n=4000, span=80); f0 = orbfit.fit(C, O); f = orbfit.fit(C, O, f0['p'], tess=0); P = orbfit.draws(f, 500); S = orbit.pack(C.fr, P, np.zeros(len(P))); T = C.o['track']; tb = np.array(T['btjd']); ob = known.tess(C.o['sector']); u = np.array([np.ravel(known.sky2unit(x, y)) for x, y in zip(T['ra'], T['dec'])]); ts = tb - (ob(tb) * u).sum(1) / cloud.CC; Q = orbit.Orbits(S['bary'], S['jd'], ts[0] + 2457000 - 3, ts[-1] + 2457003); R = []
    for t, ra, de in zip(ts, T['ra'], T['dec']): r, d = known.unit2sky(Q.seen(t + 2457000, ob(t))[0]); R.append([((r - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600, (d - de) * 3600])
    R = np.array(R); x = ts - ts.mean(); m = R.mean(0); v = (R * x[:, None, None]).sum(0) / (x**2).sum(); print(no, C.o['name'], 'ground only: chi2 %.1f for %d numbers' % (f['chi_ground'], 2 * len(O)), f['el'], '\n   ground minus TESS at mid-sector E %.1f N %.1f arcsec (error of the ground orbit %.1f %.1f; TESS about 4), speed %.2f %.2f arcsec/day (%.2f %.2f; TESS about 0.5)' % (*m[:, 0], *m.std(1), *v[:, 0], *v.std(1)))
