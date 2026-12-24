"""Link every peak over ZMIN of one field with every peak of other sectors (slow range, saved lists). Known objects are kept as a
check that the tool finds them. Reversed lists give the chance rate (velocity turned round). python -m methods.allpairs ZMIN"""
import search, json, os, sys, itertools, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from methods import forced, forced_test as ft
import link
L = {(19, 1, 1): 'results/part-gates/s0019_1_1_slow.json', (19, 1, 2): 'results/part-gates/s0019_1_2_slow.json', (19, 1, 4): 'results/part-gates/s0019_1_4_slow.json', (23, 1, 2): 'results/part-gates/s0023_1_2_slow.json',
     (50, 1, 2): 'results/part-epoch2/s0050_1_2_slow.json', (59, 1, 4): 'results/part-epoch2/s0059_1_4_slow.json', (73, 1, 3): 'methods/fields/s0073_1_3_slow.json'}


def load(j, zmin):
    r = json.load(open(L[j])); F = ft.field(*j); F.tref = r['tref']; P = r.get('peaks', r); out = {}
    for n in ('fwd', 'rev'): out[n] = [(forced.track(F, h, (6., 1.)), h) for h in P[n] if h['good'] and h['z'] >= zmin and 'tx' in h]
    return out


def one(a):
    f = link.fit([a[0], a[1]]); return link.verdict(f) == 'LINK', None if f is None else {k: round(f[k], 3) for k in ('prob', 'a', 'e', 'i', 'r')}


if __name__ == '__main__':
    z = float(sys.argv[1]); X = {j: load(j, z) for j in L}; J = []
    for a, b in itertools.combinations(X, 2):
        if a[0] == b[0] or {a[0], b[0]} in ({19, 23}, {19, 50}, {23, 59}, {23, 73}, {50, 59}, {50, 73}): continue
        for n in ('fwd', 'rev'): J += [(n, a, b, p, q) for p in X[a][n] for q in X[b][n]]
    t = time.time()
    with ProcessPoolExecutor(3) as p: R = list(p.map(one, [(j[3][0], j[4][0]) for j in J], chunksize=10))
    for n in ('fwd', 'rev'): print(n, 'pairs', sum(j[0] == n for j in J), 'links', sum(r[0] for r, j in zip(R, J) if j[0] == n))
    for r, (n, a, b, p, q) in zip(R, J):
        if r[0]: print(n, a, (round(p[1]['x']), round(p[1]['y']), round(p[1]['z'], 1)), b, (round(q[1]['x']), round(q[1]['y']), round(q[1]['z'], 1)), r[1], [o['name'] for o in p[1].get('known', [])][:1])
    print(f'{time.time()-t:.0f} s')
