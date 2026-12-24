"""Fit pairs by hand. python tools/p/pair.py FIELD MODE FIELD MODE [zmin1]   every forward pair of the two lists, links only"""
import sys, numpy as np, lite, link_all as A
from lite import link
a = sys.argv; F = lite.collect(); K = A.known_files(); T = []
for f, m in ((a[1], a[2]), (a[3], a[4])):
    J = F[f, m]['json']; L = lite.Lite(J, m); t = []
    for h in J['peaks']['fwd']:
        if h['good'] and h['z'] >= 6.5: q = L.track(h); q.update(h=h, delta=h['delta'], key=(f, m), V=A.vest(J, h)[0], known=[k['name'] for k in h.get('known', [])] + [n for x, y, n in K.get((f, m), []) if np.hypot(x - h['x'], y - h['y']) < 2]); t.append(q)
    T.append(t)
if T[0][0]['line']['start'] > T[1][0]['line']['start']: T = T[::-1]
n = 0
for x in T[0]:
    for y in T[1]:
        if x['z'] < float(a[5] if len(a) > 5 else 6.5): continue
        q = link.fit([x, y]); n += 1
        if link.verdict(q) == 'LINK': print(x['id'], x['z'], x['known'], '+', y['id'], y['z'], y['known'], '| chi2 %.2f prob %.2f | r %.2f +- %.2f a %.1f e %.2f i %.1f' % (q['chi2'], q['prob'], q['r'], q['sigma_r'], q['a'], q['e'], q['i']), '| dV', A.dmag(x, y, q), '| distance on the orbit', np.round(A.dists(x, y, q), 1), 'fitted inside the sectors', round(x['delta'], 1), round(y['delta'], 1))
print(n, 'pairs tried')
