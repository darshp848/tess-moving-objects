"""The objects short_arc.py left out: why, and the same comparison on other dates (their orbit's own epoch, or first/last date with the day unknown)."""
import re, sys
from collections import Counter
src = open(r'.\short_arc.py', encoding='utf-8').read(); exec(src[:src.index('R = {n: [] for n in OUR}')])
left = []
for z in D:
    try: helio(z); jdof(z['first_obs']); jdof(z['last_obs'])
    except Exception as e: left.append((z, type(e).__name__))
print(len(left), 'left out:', Counter((e, 'no tp' if z['tp'] is None else '', 'no date' if not z['first_obs'] else re.sub(r'\d', '9', z['first_obs'])) for z, e in left).most_common(6)); print('examples', [(z['full_name'].strip(), z['first_obs'], z['last_obs'], z['data_arc'], z['epoch']) for z, _ in left[:5]])
R = {n: [] for n in OUR}; none = []
for z, _ in left:
    try: f = helio(z)
    except Exception: none.append(z['full_name'].strip()); continue
    ts = set()
    for d in (z['first_obs'], z['last_obs']):
        m = re.match(r'(\d{4})(?:-(\d\d|\?\?))?(?:-(\d\d|\?\?))?', d or '')
        if m:
            y, mo, dd = m.groups(); ts |= {jdof(f'{y}-{k:02d}-{int(dd) if dd and dd != "??" else 15:02d}') for k in ([int(mo)] if mo and mo != '??' else range(1, 13))}
    if not ts or float(z['data_arc'] or 0) < 400: ts.add(float(z['epoch']))
    for t in ts:
        if not TE[0, 0] < t < TE[-1, 0]: continue
        X, r = see(f, t, 'sun')
        for n in OUR: Y, y = see(ours(n), t, 'bary'); R[n].append((sep(X, Y), z['full_name'].strip(), str(np.datetime64('2000-01-01') + int(t - 2451545)), round(r, 1), round(y, 1), z['data_arc'], z['condition_code'], z['H']))
print('no orbit at all:', none[:10], len(none))
for n in OUR: print(n, len({x[1] for x in R[n]}), 'objects compared; nearest:', [(round(x[0], 1), *x[1:7]) for x in sorted(R[n])[:4]])
