"""Poisson tests of forward minus reversed, from table.csv.  python review/reversed/excess.py"""
import pandas as pd, numpy as np
from pathlib import Path
from scipy.stats import binomtest
t = pd.read_csv(Path(__file__).resolve().parent / 'table.csv')
t['gates'] = t.src.str.contains('gates'); t['sec'] = t.field.str[1:5].astype(int)
def line(name, q):
    for thr in (7.5, 6.5):
        f, k, un, r = [int(q[c + str(thr)].sum()) for c in ('fwd_good_', 'fwd_known_', 'fwd_unexpl_', 'rev_good_')]
        # two-sided probability of a split at least this uneven if forward-unexplained and reversed were the same Poisson rate
        p = binomtest(un, un + r, .5).pvalue if un + r else 1.
        print(f'{name:38s} n={len(q):2d} z>={thr}: fwd {f:4d} known {k:3d} unexplained {un:4d} | rev {r:4d} | excess {un-r:+4d} +- {np.sqrt(un+r):.1f}  p={p:.3g}')
for mode in ('fast', 'slow'):
    m = t[t['mode'] == mode]; print('==', mode)
    line('all fields', m); line('survey fields (no gates, no epoch2)', m[m.src.str.contains('part-[a-d]$')]); line('gates', m[m.gates])
    s = m[m.src.str.contains('part-[a-d]$')]
    line('survey, sectors 2-4', s[s.sec.isin([2, 3, 4])]); line('survey, sectors 7-9', s[s.sec.isin([7, 8, 9])]); line('survey, sectors 6,11-13 (|b|<25)', s[s.sec.isin([6, 11, 12, 13])]); line('survey, sectors 17-23', s[s.sec.between(17, 23)])
    line('|gal lat| < 25', m[m.gal_lat.abs() < 25]); line('|gal lat| >= 25', m[m.gal_lat.abs() >= 25])
    line('|ecl lat| about 12', m[(m.ecl_lat.abs() < 15)]); line('|ecl lat| about 24', m[(m.ecl_lat.abs() > 15)])
