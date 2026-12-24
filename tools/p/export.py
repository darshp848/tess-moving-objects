"""Orbits of the linked objects for ground work: results/part-linker/orbits.json (barycentric ICRF state, covariance, elements) and ephem_NAME.csv
(geocentric place every 10 days, 2010 to 2026 within the planet table, with the 1-sigma error ellipse from the fit)."""
import json, csv, numpy as np, lite, third, link_all as A
from lite import link, ephem
O = {'N1': [('s0020_1_2', 'fast', 737.8, 731.7), ('s0047_1_1', 'fast', 1366.5, 617.3)], 'N2': [('s0006_1_2', 'fast', 203.4, 1338.8), ('s0034_1_3', 'fast', 286.4, 1828.9)],
     'N3': [('s0009_1_3', 'fast', 1667.5, 1818.4), ('s0036_1_2', 'fast', 886.7, 734.9), ('s0064_2_4', 'fast', 1791.1, 829.4)], 'N4': [('s0020_1_2', 'slow', 682.8, 333.8), ('s0047_1_2', 'slow', 988.6, 845.9), ('s0060_1_1', 'slow', 1180.6, 1404.0)],
     'N5': [('s0001_1_1', 'fast', 1338.5, 470.8), ('s0028_1_2', 'fast', 126.7, 1046.1), ('s0069_1_4', 'fast', 1066.2, 1675.2)],
     'N8': [('s0028_1_1', 'slow', 526.5, 1089.4), ('s0068_1_2', 'slow', 629.8, 922.7), ('s0096_1_1', 'slow', 651.1, 732.9)], 'N9': [('s0009_1_1', 'fast', 313.4, 692.8), ('s0035_2_3', 'fast', 1375.1, 540.1), ('s0062_2_4', 'fast', 371.2, 1676.5), ('s0089_2_1', 'fast', 926.3, 972.0)],
     'MIT5': [('s0002_1_1', 'slow', 430., 931.8), ('s0029_1_1', 'slow', 538.8, 989.), ('s0069_1_1', 'slow', 1719.6, 1410.6)],
     'A13': [('s0020_1_1', 'slow', 1120.4, 1823.7), ('s0047_1_1', 'slow', 1704.9, 1823.1)]}
out = {}; from astropy.time import Time
for n, T in O.items():
    t = [third.track(*q) for q in T]; q, D, P = third.cloud(t, 300); S = []
    for p in P: rho = 1 / p[4]; u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; S.append(np.r_[D.o0 + rho * u, rho * (p[2] * D.F[0] + p[3] * D.F[1]) + rho * p[5] * u])
    S = np.array(S); ep = D.t0 - 1 / P[0][4] / link.C; out[n] = dict(peaks=[list(x) for x in T], z=[x['z'] for x in t], chi2=round(q['chi2'], 2), dof=q['dof'], prob=round(q['prob'], 3), epoch_jd_tdb=float(ep), frame='barycentric ICRF, au and au/day', state=S[0].tolist(), covariance=np.cov(S[1:].T).tolist(), heliocentric={k: round(q[k], 4) for k in ('r', 'sigma_r', 'a', 'e', 'i', 'q')}, source='straight lines of TESS peaks only, link.py; 4 giant planets')
    ts = np.arange(link.PT[0] + 40, link.PT[-1] - 40, 10.); ts = ts[(ts > 2458340) & (ts < 2461390)]; E = ephem.earth(ts); U = np.array([link.model(p, D.F, D.o0, D.t0, ts, E, link.PT[0], link.PP, link.MASS) for p in P[:151]]); sun = link.PP[np.round(ts - link.PT[0]).astype(int), 0] - E; el = np.degrees(np.arccos((U[0] * sun).sum(1) / np.linalg.norm(sun, axis=1)))
    with open(lite.R / f'results/part-linker/ephem_{n}.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow('jd_tdb date ra_deg dec_deg rate_ra_arcsec_h rate_dec_arcsec_h elongation_deg sigma_major_arcsec sigma_minor_arcsec'.split())
        for k in range(len(ts) - 1):
            f = link.frame_at(np.degrees(np.arctan2(U[0, k, 1], U[0, k, 0])), np.degrees(np.arcsin(U[0, k, 2]))); y = np.stack([U[1:, k] @ f[0], U[1:, k] @ f[1]], 1) * link.AS; s = np.sqrt(np.linalg.eigvalsh(np.cov(y.T))); r = np.array([U[0, k + 1] @ f[0], U[0, k + 1] @ f[1]]) / (U[0, k + 1] @ f[2]) * link.AS / 240
            if el[k] > 70: w.writerow([ts[k], Time(ts[k], format='jd').isot[:10], round(np.degrees(np.arctan2(U[0, k, 1], U[0, k, 0])) % 360, 5), round(np.degrees(np.arcsin(U[0, k, 2])), 5), round(r[0], 2), round(r[1], 2), round(el[k]), round(s[1], 1), round(s[0], 1)])
    print(n, out[n]['chi2'], out[n]['dof'], out[n]['prob'], out[n]['heliocentric'])
json.dump(out, open(lite.R / 'results/part-linker/orbits.json', 'w'), indent=1)
