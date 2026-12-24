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

# ---- split by speed, from the peak lists (needs /home/user/work-r/reversed/peaks.json from collect.py)
import json
P = pd.DataFrame(json.load(open('/home/user/work-r/reversed/peaks.json'))); P['sp'] = np.hypot(P.vx, P.vy)
P = P[P.good & ~((P.dir == 'fwd') & P.is_known)]
print('\n== unexplained forward against reversed, by speed (all fields)')
for mode, edges in (('fast', (5.4, 10, 14, 16, 17, 18, 18.7)), ('slow', (.6, 2, 3, 4, 5, 6.6))):
    for thr in (7.5, 6.5):
        q = P[(P['mode'] == mode) & (P.z >= thr)]; f = np.histogram(q[q.dir == 'fwd'].sp, edges)[0]; r = np.histogram(q[q.dir == 'rev'].sp, edges)[0]
        print(f'{mode} z>={thr} px/day edges {edges}: fwd {f.tolist()} rev {r.tolist()}')
q = P[(P['mode'] == 'fast')]
for thr in (7.5, 6.5):
    for nm, m in (('below 14 px/day', q.sp < 14), ('14 px/day and more', q.sp >= 14)):
        a = int(((q.z >= thr) & m & (q.dir == 'fwd')).sum()); b = int(((q.z >= thr) & m & (q.dir == 'rev')).sum())
        print(f'fast z>={thr} {nm}: fwd unexplained {a} rev {b} excess {a-b:+d} +- {np.sqrt(a+b):.1f} p={binomtest(a, a+b, .5).pvalue:.3g}')
    for nm, m in (('|ecl lat| 12, 14 px/day and more', (q.ecl_lat.abs() < 15) & (q.sp >= 14)), ('|ecl lat| 24, 14 px/day and more', (q.ecl_lat.abs() > 15) & (q.sp >= 14))):
        a = int(((q.z >= thr) & m & (q.dir == 'fwd')).sum()); b = int(((q.z >= thr) & m & (q.dir == 'rev')).sum())
        print(f'fast z>={thr} {nm}: fwd unexplained {a} rev {b} excess {a-b:+d} +- {np.sqrt(a+b):.1f}')
print('\n== per field, smallest probabilities (unexplained forward against reversed, two-sided)')
rows = []
for _, r in t.iterrows():
    for thr in (7.5, 6.5):
        a, b = int(r[f'fwd_unexpl_{thr}']), int(r[f'rev_good_{thr}'])
        if a + b: rows.append((binomtest(a, a + b, .5).pvalue, r.field, r['mode'], thr, a, b))
for p, *x in sorted(rows)[:12]: print(f'  p={p:.4f}', *x)
print(f'  {len(rows)} tests; {sum(p < .05 for p, *x in rows)} below 0.05, {sum(p < .05 and x[3] > x[4] for p, *x in rows)} of them with forward larger')
