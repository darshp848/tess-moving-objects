#!/usr/bin/env python3
"""TESS CCDs that hold a linked orbit.  link_where.py TRACKS.json C_TOOLS_DIR   (tess-point for the CCD, spread from the link covariance)"""
import sys, os, json, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [R, sys.argv[2]]
import link, ephem
from search import orbit, known
from tess_stars2px import tess_stars2px_function_entry as where
T = json.load(open(sys.argv[1])); f = link.fit(T); D = link.Data(sorted(T, key=lambda q: q['line']['start'])); p, c, cov = link.lm(D, np.array(f['par'])); P = p + 1.5 * np.random.default_rng(0).multivariate_normal(np.zeros(6), cov, 60, method='eigh'); P[0] = p
for s, d in sorted(known.sector_days().items()):
    a, b = known.day_btjd(d[0]) + 2457000, known.day_btjd(d[-1]) + 2457001
    if a < link.PT[0] + 40 or b > link.PT[-1] - 40: continue
    j = np.array([a + 1, (a + b) / 2, b - 1]); U = np.array([link.model(q, D.F, D.o0, D.t0, j, ephem.tess(j), link.PT[0], link.PP, link.MASS) for q in P]); U /= np.linalg.norm(U, axis=2)[..., None]
    ra, de = np.degrees(np.arctan2(U[..., 1], U[..., 0])) % 360, np.degrees(np.arcsin(U[..., 2])); w = where(np.arange(3), ra[0], de[0], trySector=s); 
    hit = [(int(i), int(cam), int(ccd), round(float(x) - 45, 1), round(float(y) - 1, 1)) for i, sec, cam, ccd, x, y in zip(w[0], w[3], w[4], w[5], w[6], w[7]) if sec == s]
    if hit: L, W = orbit.region(U[:, 1].T); print(f'S{s}', 'start/mid/end:', hit, f'mid RA {ra[0,1]:.4f} Dec {de[0,1]:.4f}, 95% region {L*3600/21:.1f} x {W*3600/21:.1f} px, px/day {np.degrees(np.arccos(np.clip(U[0,0]@U[0,2],-1,1)))*3600/21/(j[2]-j[0]):.1f}', flush=True)
