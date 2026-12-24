"""Counts of tools/splits_test.py, both versions of the flag. python tools/splits_test_report.py OUT.json"""
import json, sys, numpy as np
Z = json.load(open(sys.argv[1])); C = Z['cases']; K = lambda k: [c for c in C if c['kind'] == k]; T, Y, W, F = map(K, ('true', 'synthetic', 'wrong', 'far')); fr = lambda L, f: f'{sum(bool(f(c)) for c in L)}/{len(L)} = {100*np.mean([bool(f(c)) for c in L]):.1f}%' if L else '-'
a = lambda c: c['chi_p'] < .001; v2 = lambda c: c['flags']; v1 = lambda c: c.get('v1', c['flags']); v3 = lambda c: a(c) or v2(c)
print('assumed scatter, arcsec', {k: round(v, 3) for k, v in Z['site_rms'].items()})
for n, L in (('TRUE arcs, real positions', T), ('TRUE arcs, artificial noise', Y)): print(f'{n}: flagged by version 3', fr(L, v3), '| version 2', fr(L, v2), '| version 1', fr(L, v1), '| chi-square alone', fr(L, a))
for o in dict.fromkeys(c['obj'] for c in T): L = [c for c in T if c['obj'] == o]; print('  ', o, 'v2', fr(L, v2), 'v1', fr(L, v1), 'chi', fr(L, a), 'cover', {q: round(float(np.mean([c['cover'][q] for c in L])), 3) for q in 'raei'})
print('range holds the JPL value:', {q: fr(T, lambda c: c['cover'][q]) for q in 'raei'}, 'all four', fr(T, lambda c: all(c['cover'].values())))
for lo, hi in ((.5, 1), (1, 3), (3, 10), (10, 30.1), (3, 30.1)):
    L = [c for c in W if lo <= c['r'] < hi]; print(f'WRONG {lo}-{hi}": v2', fr(L, v2), 'right night', fr([c for c in L if v2(c)], lambda c: c['named']), '| v1', fr(L, v1), 'right night', fr([c for c in L if v1(c)], lambda c: c['named_v1']), '| chi', fr(L, a))
print('far source', fr(F, v2)); G = [c for c in W if c['r'] >= 3 and not v2(c)]; print('missed by v2, 3" and more (object, off, would notice, nights):', [(c['obj'], round(c['r'], 1), c['notice'] and round(c['notice'], 1), c['nights']) for c in G])
E = [c for c in W if c['notice'] and np.isfinite(c['notice'])]; print('off by more than the "would notice" number:', fr([c for c in E if c['r'] > c['notice']], v2), '| by less:', fr([c for c in E if c['r'] <= c['notice']], v2))
