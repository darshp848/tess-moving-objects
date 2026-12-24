import search, json, numpy as np
from search import cuts, inject
def soft(h, thr=None):
    """Same cuts; a peak that fails may lose its worst negative segment. Returns (ok, z used)."""
    if cuts.good(h, thr): return True, h['z']
    s, w = np.array(h['seg'], float), np.array(h['segd'], float); W = w.sum(); e = h['z'] * np.sqrt(w / max(W, 1e-9)); d = np.where(w > .03 * W, s - e, 99); k = int(d.argmin())
    if s[k] >= 0: return False, h['z']
    n = s * np.sqrt(w); s2, w2 = s.copy(), w.copy(); s2[k] = 0; w2[k] = 0; z = float((n.sum() - n[k]) / np.sqrt(max(W - w[k], 1e-3))); g = dict(h, seg=s2.tolist(), segd=w2.tolist(), z=z); g.pop('z0loc', None); return bool(cuts.good(g, thr)), z
if __name__ == '__main__':
    R = '/home/user/runs'; tot = [0, 0]
    for nm, p, I in (('test 2 cube', f'{R}/pm/peaks_fast_m_fwd.json', [o for o in json.load(open('data/s0019_1_2/inj_m.json'))['faint'] if o['frac'] > .5]), ('test 7 cube', f'{R}/honest/peaks_fast_h_fwd.json', json.load(open('data/s0019_1_2/inj_h.json')))):
        P = json.load(open(p)); a = inject.match(I, P, 'fast', 7.5, need=lambda h, v: cuts.good(h)) > 0
        for v in P.values():
            for h in v['hits']: ok, z = soft(h); h['z'] = z if ok else 0.
        b = inject.match(I, P, 'fast', 7.5) > 0; print(nm, 'found before', a.sum(), 'after', b.sum(), 'of', len(I), 'lost', (a & ~b).sum()); tot[0] += a.sum(); tot[1] += b.sum()
    print('injections', tot); c = [0, 0]
    for p in (f'{R}/pm/peaks_fast_m_rev.json', 'data/s0073_1_3/peaks_fast_rev.json', 'data/s0073_1_4/peaks_fast_rev.json', 'data/s0086_1_4/peaks_fast_rev.json', 'data/s0059_1_1/peaks_fast_rev.json', 'data/s0019_1_4/peaks_slow_rev.json', 'data/s0073_1_3/peaks_slow_rev.json', 'data/s0073_1_4/peaks_slow_rev.json', 'data/s0086_1_4/peaks_slow_rev.json', 'data/s0059_1_4/peaks_slow_rev.json'):
        H = [h for v in json.load(open(p)).values() for h in v['hits']]; d = lambda L: len({(round(h['x'] / 8), round(h['y'] / 8)) for h in L}); x = [h for h in H if cuts.good(h) and h['z'] >= 7.5]; y = [h for h in H if soft(h)[0] and soft(h)[1] >= 7.5]; u = [d([h for h in H if soft(h)[0] and soft(h)[1] >= 7.]), d([h for h in H if cuts.good(h) and h['z'] >= 7.])]; print(p.split('/')[-2], p.split('_')[-2] , 'reversed places over 7.5: before', d(x), 'after', d(y), '| over 7: before', u[1], 'after', u[0]); c[0] += d(x); c[1] += d(y)
    print('reversed', c)
    H = [h for v in json.load(open('data/s0059_1_1/peaks_fast_fwd.json')).values() for h in v['hits'] if np.hypot(h['x'] - 622, h['y'] - 2007) < 5]; print('peak 2 in S59:', [soft(h) for h in H])
