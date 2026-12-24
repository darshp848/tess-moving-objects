"""Counts of tools/splits_test.py. python tools/splits_test_report.py OUT.json"""
import json, sys, numpy as np
from collections import Counter
Z = json.load(open(sys.argv[1])); C = Z['cases']; T = [c for c in C if c['kind'] == 'true']; W = [c for c in C if c['kind'] == 'wrong']; F = [c for c in C if c['kind'] == 'far']; fr = lambda L, f: f'{sum(map(bool, map(f, L)))}/{len(L)} = {100*np.mean([bool(f(c)) for c in L]):.1f}%' if L else '-'
a = lambda c: c['chi_p'] < .001; fl = lambda c: bool(c['flags']); has = lambda x: (lambda c: any(q[0] == x for q in c['flags']))
print('station scatter', {k: round(v, 3) for k, v in Z['site_rms'].items()})
print('TRUE arcs flagged:', fr(T, fl), '| rule a alone (before):', fr(T, a), '| b', fr(T, has('b')), 'c', fr(T, has('c')), 'd', fr(T, has('d')))
for o in dict.fromkeys(c['obj'] for c in T): L = [c for c in T if c['obj'] == o]; print('  ', o, fr(L, fl), 'before', fr(L, a), 'cover', {q: round(float(np.mean([c['cover'][q] for c in L])), 3) for q in 'raei'}, 'median width of a', round(float(np.median([c['width_a'] for c in L])), 3))
print('range holds the JPL value:', {q: fr(T, lambda c: c['cover'][q]) for q in 'raei'}, 'all four', fr(T, lambda c: all(c['cover'].values())))
for lo, hi in ((.5, 1), (1, 3), (3, 10), (10, 30.1), (3, 30.1)):
    L = [c for c in W if lo <= c['r'] < hi]; G = [c for c in L if fl(c)]; print(f'WRONG {lo}-{hi}": flagged', fr(L, fl), '| before', fr(L, a), '| caught only by the new rules', sum(fl(c) and not a(c) for c in L), '| only by the old', sum(a(c) and not any(q[0] in 'bcd' for q in c['flags']) for c in L), '| right night named', fr(G, lambda c: c['named']))
L = [c for c in W if c['r'] >= 3]; ok = lambda c: c['pred_err'] is not None and c['r'] > 5 * c['pred_err']
print('3" and more, place known to better than r/5:', fr([c for c in L if ok(c)], fl), 'named', fr([c for c in L if ok(c) and fl(c)], lambda c: c['named']), '| not so well known:', fr([c for c in L if not ok(c)], fl), 'before', fr([c for c in L if not ok(c)], a)); print('far source', fr(F, fl))
print('missed, 3" and more:', [(c['obj'], round(c['r'], 1), c['pred_err'] and round(c['pred_err'], 1), c['nights']) for c in L if not fl(c)][:20])
