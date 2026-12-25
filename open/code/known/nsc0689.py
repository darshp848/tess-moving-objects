"""NSC0689 (F. Giorgi, Zenodo 25157200): place from its published barycentric state alone, carried with the planets to the two TESS peaks (S29 = C48, S2 = the 883.6, 863.8 peak). nsc0689.py KNOWNDIR"""
import sys; from cloudfit import *; import csv
q = next(r for r in csv.DictReader(open(D / 'supp/Table_S1_catalogue.csv')) if r['catalogue_name'] == 'NSC0689'); ep = float(q['epoch_mjd_tdb']) + 2400000.5; S_ = A.S; sb = np.r_[S_[0, 10].compute(ep), (S_[0, 10].compute(ep + .5) - S_[0, 10].compute(ep - .5))] / A.AU
y = np.array([float(q[k]) for k in ('x_au', 'y_au', 'z_au', 'vx_au_d', 'vy_au_d', 'vz_au_d')]) - sb
for nm, t, ra, de in (('S29 C48', 2101.33, 352.497, -32.7517), ('S2 (883.6, 863.8)', 1367.79, 347.9484, -32.4687)):
    t += 2457000; ob = np.array([np.interp(t, TESS[:, 0], TESS[:, i]) for i in (1, 2, 3)]) - S_[0, 10].compute(t) / A.AU; m = model(y, ep, np.array([t - 5, t, t + 5]), np.array([ob] * 3), T, gm, G0, 4.)[1]; a, d = np.degrees(np.arctan2(m[1], m[0])) % 360, np.degrees(np.arcsin(m[2])); print(nm, 'orbit %.5f %.5f' % (a, d), 'peak minus orbit arcsec: RA %.1f Dec %.1f' % ((ra - a) * np.cos(np.radians(d)) * 3600, (de - d) * 3600))
