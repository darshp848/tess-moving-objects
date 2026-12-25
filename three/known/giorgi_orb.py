"""Giorgi Table S1: heliocentric elements from its state vectors (its own elements are barycentric). giorgi_orb.py S1.csv OUT.csv"""
import sys, csv, numpy as np, core
w = csv.writer(open(sys.argv[2], 'w')); w.writerow('name q e i om w tp epoch first_obs last_obs'.split()); n = 0; EC = np.radians(23.4392911); R = np.array([[1, 0, 0], [0, np.cos(EC), np.sin(EC)], [0, -np.sin(EC), np.cos(EC)]])
for r in csv.DictReader(open(sys.argv[1])):
    if not r['x_au']: continue
    t = float(r['epoch_mjd_tdb']) + 2400000.5; X = np.array([float(r[k]) for k in ('x_au', 'y_au', 'z_au', 'vx_au_d', 'vy_au_d', 'vz_au_d')]); i = int(np.floor(t - core.TG)); f = t - core.TG - i; s = core.P[i, 0] * (1 - f) + core.P[i + 1, 0] * f; x = R @ (X[:3] - s); v = R @ (X[3:] - (core.P[i + 1, 0] - core.P[i, 0])); d = np.linalg.norm(x); a = 1 / (2 / d - v @ v / core.GM); h = np.cross(x, v); ev = np.cross(v, h) / core.GM - x / d; e = np.linalg.norm(ev); inc = np.arccos(h[2] / np.linalg.norm(h)); N = np.arctan2(h[0], -h[1]); nh = np.array([np.cos(N), np.sin(N), 0]); m = np.cross(h / np.linalg.norm(h), nh); w_ = np.arctan2(ev @ m, ev @ nh)
    if e >= 1: continue
    nu = np.arctan2(np.cross(ev, x) @ h / np.linalg.norm(h), ev @ x); E = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(nu / 2)); M = E - e * np.sin(E); tp = t - M / np.sqrt(core.GM / a**3); n += 1
    w.writerow([r['catalogue_name'] + (' ' + r['fmg_name'] if r['fmg_name'] else ''), a * (1 - e), e, np.degrees(inc), np.degrees(N) % 360, np.degrees(w_) % 360, tp, t, r['first_date_utc'], r['last_date_utc']])
print('orbits with a state', n)
