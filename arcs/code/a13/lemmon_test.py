"""Test only: do the Mt Lemmon night sums (branch archive-hunt) and the Pan-STARRS sum ask for the same change of the A13 orbit? The one free number t moves the orbit along the least certain direction of the fit to the ten single images."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import numpy as np, pred
from scipy.stats import chi2
s, f = pred.fit('A13'); p0, _, cov = f; Dg = 1 / np.sqrt(np.diag(cov)); W, U = np.linalg.eigh(cov * np.outer(Dg, Dg)); ax = U[:, -1] * np.sqrt(W[-1]) / Dg
N = [('2020-12-19T08:40:45', 120.84060, 40.38000, .30), ('2021-02-15T06:05:54', 119.25497, 40.61999, .32), ('2024-03-12T05:22:21', 126.03415, 39.30006, .33)]; ts = np.arange(-5, 6, .05); C = []; D = []
for t in ts:
    ra, de, _ = pred.at(s, (p0 + t * ax, 0, cov), [n[0] for n in N], ['G96'] * 3); d = np.array([[(n[1] - a) * np.cos(np.radians(b)) * 3600, (n[2] - b) * 3600] for n, a, b in zip(N, ra, de)]); D.append(d); C.append(sum((d[i]**2).sum() / N[i][3]**2 for i in range(3)))
C = np.array(C); j = C.argmin(); st = [t for t, c in zip(ts, C) if c < C[j] + 1]; P = 0.88; k = abs(ts - P).argmin(); k0 = abs(ts).argmin()
R = dict(lemmon_t=round(float(ts[j]), 2), lemmon_1sigma=[round(float(st[0]), 2), round(float(st[-1]), 2)], chi2_at_best=round(float(C[j]), 1), chi2_at_old_orbit=round(float(C[k0]), 1), chi2_at_panstarrs_orbit=round(float(C[k]), 1), numbers=6, chance_at_panstarrs_orbit=round(float(chi2.sf(C[k], 6)), 3), panstarrs_t=[.88, .09], misses_at_panstarrs_orbit=np.round(D[k], 2).tolist(), misses_at_old_orbit=np.round(D[k0], 2).tolist(), note='errors of the night places as given in extra_mt_lemmon.md; sums, not single images'); print(R); json.dump(R, open(pred.R / 'work/A13_two_sums_test.json', 'w'), indent=1)
