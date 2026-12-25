"""Writes the tables of open/LEMMON.md from the result files (text parts are in this file)."""
import json, os, glob, sys, time; S = os.environ['S'] + '/g96/'; R = os.environ['R']; import loss
r = lambda n: json.load(open(f'{S}res/{n}_45.json')) if os.path.exists(f'{S}res/{n}_45.json') else (json.load(open(f'{S}res_v2/{n}_45.json')) if os.path.exists(f'{S}res_v2/{n}_45.json') else None); l = lambda n: json.load(open(f'{S}lists/{n}.json'))
T = json.load(open(R + '/code/lemmon/verdicts.json')); o = []
o.append('| Known object | V in TESS | Nights | S/N of the sum | Moved clouds as high | Distance from the true place | Came back |\n|---|---|---|---|---|---|---|')
for n in ('K41', 'K02', 'K30', 'K31', 'K32', 'K44'):
    q = r(n); k = round(q['p'] * (q['n_moved'] + 1)) - 1; good = q['miss_arcsec'] < 3; o.append(f"| {q['name'].split(' ', 3)[3]} (S{q['sector']}) | {q['V']:.1f} | {q['nights']} | {q['sn']:.1f} | {k} of {q['n_moved']} | {q['miss_arcsec']:.1f} arcsec | {'yes' if good and q['p'] <= .01 else 'at the place, but over the limit of 1 in 100' if good else 'no'} |")
o.append('\n@@\n\n| Signal | V in TESS | Nights within 45 days (used) | S/N of the best track (moved clouds: middle, highest) | Moved clouds as high | Lost of 40 stars: brightness of TESS, 0.7 mag fainter | Verdict and doubt |\n|---|---|---|---|---|---|---|')
for n in 'C16 C6 C5 C39 C13 C25 C72 C44 C47 C49 C50 C10 C4 C67 C21 C59 C53 C15 C63 C78'.split():
    q = r(n); L = l(n); m = len({k for k, v in L['nights'].items() if v['frac'] > .3})
    if not q: o.append(f"| {n} | {L['V']:.1f} | {m} (0) | not summed | | | {T.get(n, '')} |"); continue
    a = [loss.loss(q, k)['lost'] for k in ('V', 'V+0.7')]; k = round(q['p'] * (q['n_moved'] + 1)) - 1; o.append(f"| {n} | {q['V']:.1f} | {m} ({q['nights']}) | {q['sn']:.1f} ({q['moved_median']:.1f}, {q['moved_top'][0]:.1f}) | {k} of {q['n_moved']} | {a[0]}, {a[1]} | {T.get(n, '')} |")
print('\n'.join(o))
