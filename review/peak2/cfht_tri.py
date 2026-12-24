"""CFHT, second try (post hoc, NOT the rule T7): a source that keeps the same offset from the predicted place in three sets
taken at different times (2009-09-19 g; 2009-09-20 g; 2009-09-20 i, 1.7 h later) must move with the object. Raw Elixir WCS
(my Gaia tie failed), so offsets of up to 25" are searched and 1" is allowed between sets.
T(E, N) = smallest of the three set sums (each the summed single-image S/N / sqrt(n), maximum within 1")."""
import json, numpy as np, cfht
from scipy.ndimage import map_coordinates, maximum_filter
H = {h['obs']: h for h in json.load(open('cadc_search.json'))['hits'] if h['instrument'] == 'MegaPrime'}; P = {}; Ld = {}
SETS = {'N2 g': [1118978, 1118979], 'N3 g': [1119092, 1119093, 1119094], 'N3 i': [1119102, 1119103, 1119104]}
for ids in SETS.values():
    for i in ids:
        m = H[str(i)]['mjd'] + float(H[str(i)]['exptime']) / 2 / 86400; P[i] = (m, *cfht.place(m)); L = cfht.load(cfht.W + f'{i}_own.fits', m); L['off'] = np.zeros(2); Ld[i] = L
g = np.arange(-45, 45.01, .2); GE, GN = np.meshgrid(g, g); R = np.hypot(GE, GN); S = {}
for lab, ids in SETS.items():
    a = np.zeros(GE.shape)
    for i in ids:
        m, ra, de = P[i]; x, y = cfht.pix(Ld[i], ra + GE / 3600 / np.cos(np.radians(de)), de + GN / 3600); a += np.nan_to_num(map_coordinates(Ld[i]['sn'], [y, x], order=1, cval=0.))
    S[lab] = maximum_filter(a / np.sqrt(len(ids)), 11)        # maximum within 1"
T = np.minimum(np.minimum(S['N2 g'], S['N3 g']), S['N3 i']); pk = (T == maximum_filter(T, 15)) & (T >= 4); ys, xs = np.where(pk); out = []
for y, x in sorted(zip(ys, xs), key=lambda q: -T[q[0], q[1]]): out.append(dict(E=float(GE[y, x]), N=float(GN[y, x]), dist=float(R[y, x]), T=float(T[y, x]), N2g=float(S['N2 g'][y, x]), N3g=float(S['N3 g'][y, x]), N3i=float(S['N3 i'][y, x])))
print('places where all three sets show >= 4 at the same offset from the prediction (within 45"):', len(out))
for o in out[:12]: print({k: round(v, 1) for k, v in o.items()})
# how often do two sets alone agree by chance: pairs
for a_, b_ in (('N2 g', 'N3 g'), ('N3 g', 'N3 i')):
    M = np.minimum(S[a_], S[b_]); print('pairs', a_, b_, 'places >= 5:', int(((M == maximum_filter(M, 15)) & (M >= 5)).sum()), 'in', round(float(np.pi * 45 ** 2 / 3600), 2), 'sq arcmin')
json.dump(dict(note='post hoc, raw WCS', triple=out, area_sq_arcsec=float(90 * 90)), open('t7_cfht_triple.json', 'w'), indent=1)
