import search, json, numpy as np
from search import cuts, inject
def good_w(h, thr=None, rest=.65):
    q = cuts.stats(h); z = h['z0loc'] if 'z0loc' in h else h['z']; s = np.array(h['seg']); w = np.array(h['segd']); f = w / max(w.sum(), 1e-3); e = z * np.sqrt(f); m = np.minimum(1, 8 * f); c = float((m * (s - e) ** 2 / (1 + (.3 * e) ** 2))[w > .5].sum()); k = f > .06
    return (thr is None or h['z'] >= thr) and q['nseg'] >= 4 and c <= 3.5 * max(m[w > .5].sum() - 1, 1) + 4 and q['rest'] >= rest * z and (s[k] > 0).sum() >= k.sum() - 1
if __name__ == '__main__':
    for n in ('s0023_1_2', 's0019_1_2'):
        I = json.load(open(f'/home/user/runs/ceil/{n}_slow.json')); P = json.load(open(f'/home/user/runs/ceil/{n}/peaks_slow_c_fwd.json')); a = inject.match(I, P, 'slow', 7.5) > 0; b = inject.match(I, P, 'slow', 7.5, need=lambda h, v: cuts.good(h, mode='slow')) > 0; c = inject.match(I, P, 'slow', 7.5, need=lambda h, v: good_w(h)) > 0; print(n, 'injections over 7.5: no cuts', a.sum(), 'present', b.sum(), 'weighted', c.sum(), 'gained', (c & ~b).sum(), 'lost', (b & ~c).sum())
    t = [0, 0, 0, 0]
    for f in ('s0019_1_4', 's0059_1_1', 's0059_1_4', 's0073_1_3', 's0073_1_4', 's0086_1_4'):
        H = [h for v in json.load(open(f'data/{f}/peaks_slow_rev.json')).values() for h in v['hits']]; d = lambda L: len({(round(h['x'] / 8), round(h['y'] / 8)) for h in L}); r = [d([h for h in H if g(h) and h['z'] >= z]) for z in (7.5, 6.5) for g in (lambda h: cuts.good(h, mode='slow'), good_w)]; t = [x + y for x, y in zip(t, r)]; print(f, 'reversed places over 7.5: present', r[0], 'weighted', r[1], '| over 6.5:', r[2], r[3])
    print('sum', t)
