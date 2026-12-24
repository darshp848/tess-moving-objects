"""Orbit fit of S19 1-3 slow (53, 262) with the raw slow peaks of S44 2-3 (box of session P, 13:58 UTC), and a chance count over the whole list."""
import json, sys, numpy as np
sys.path[:0] = ['/home/user/run', '/home/user/tess-moving-objects/tools/c']
import link, from_peak as fp
from search import cuts, geom
def hits(d, n): return [h for t in json.load(open(f'{d}/peaks_slow_{n}.json')).values() for h in t['hits']]
A = '/home/user/run/data/small/s0019_1_3'; B = '/home/user/run/data/s0044_2_3'
if not __import__('os').path.exists(B): B = '/home/user/run/data/small/s0044_2_3'
FA, FB = fp.Small(A, 'slow'), fp.Small(B, 'slow'); hA = max((h for h in hits(A, 'fwd') if abs(h['x'] - 53.1) < 1 and abs(h['y'] - 262.4) < 1), key=lambda h: h['z']); a = fp.convert(FA, hA)
def show(t, q): print(t, link.verdict(q), {k: round(float(q[k]), 3) for k in ('chi2', 'prob', 'r', 'sigma_r', 'a', 'e', 'i', 'q', 'rho')}, flush=True)
H = [h for h in hits(B, 'fwd') if h['z'] >= 6.5 and cuts.good(h, mode='slow')]
for h in H:
    if 887 < h['x'] < 987 and 49 < h['y'] < 767 and 1.6 < np.hypot(h['vx'], h['vy']) < 3.1: show(f"({h['x']:.1f}, {h['y']:.1f}) v {h['vx']:.2f} {h['vy']:.2f} d {h['delta']:.1f} z {h['z']:.1f} seg {h['seg']}", link.fit([a, fp.convert(FB, h)]))
# chance: every peak put at random places in the widened box, own speed
rng = np.random.default_rng(3); w = 100 * 718 / 2048**2
for n, s in (('fwd', 1), ('rev', -1)):
    K = [h for h in hits(B, n) if h['z'] >= 6.5 and cuts.good(h, mode='slow')]; X = []
    for h in sorted(K, key=lambda h: -h['z']):                                                          # simple duplicate removal by place
        if all(np.hypot(h['x'] - q['x'], h['y'] - q['y']) > 6 for q in X): X.append(h)
    ok = nl = 0; N = 20
    for h in X:
        if not 1.6 < np.hypot(h['vx'], h['vy']) < 3.1: continue
        ok += 1
        for _ in range(N):
            q = dict(h, x=rng.uniform(887, 987), y=rng.uniform(49, 767), vx=s * h['vx'], vy=s * h['vy'], va=s * h['va'], vb=s * h['vb']); T = geom.Tile(FB.w, q['tx'] + 128, q['ty'] + 128, FB.t, FB.obs, FB.tref); p = T.path(q['delta'], q['va'], q['vb']) + [q['x'], q['y']]; q['ends'] = p[[0, -1]].tolist()
            nl += link.verdict(link.fit([a, fp.convert(FB, q)])) == 'LINK'
    print(n, 'distinct peaks', len(X), 'over 7.5', sum(h['z'] >= 7.5 for h in X), 'right speed', ok, 'linked', nl, 'of', ok * N, 'expected chance links', round(w * nl / N, 5), flush=True)
