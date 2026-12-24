"""The headline table: planted objects found at n reversed signals (n = 0, 1, 2, 5), with ranges that also carry the error of the limits.
A draw takes 16 squares of 256 px of the region with replacement; the fakes AND the reversed signals of a drawn square come along, and
every limit is set anew. Written after the review of 23:20 UTC (bench/review/search.md, points 1, 3, 4, 5). usage: verdict.py NAME"""
import sys, json, numpy as np
sys.path[:0] = ['/opt/b/ours', '/home/user/tess-moving-objects/bench/search']
import compare as C
from search import geom
NS = (0, 1, 2, 5)


def factor(H, P):
    sp = np.linspace(*geom.RANGES['slow']['rate'], 5); c = lambda v: int(np.clip(v, 0, 2047)) // 256 * 256
    return [dict(h, z=h['z'] / float(np.interp(np.hypot(h['vx'], h['vy']), sp, P[f"{c(h['x'])}_{c(h['y'])}"]['sd']))) for h in H]


def lim(z, w, n):
    """Limit that leaves n of the (weighted) reversed signals; z sorted downwards."""
    k = np.searchsorted(np.cumsum(w), n + 1); return z[k] + 1e-6 if k < len(z) else (z[-1] if len(z) else 0.)


def main(name, B=5000):
    R = C.region(name); I = json.load(open(f'/opt/b/data/{name}/fakes.json'))['fakes']; V = np.array([o['V'] for o in I]); d = f'/opt/b/ours/data/{name}'; Pf, Pr = [json.load(open(f'{d}/peaks_slow{t}.json')) for t in ('_inj_fwd', '_rev')]
    O = C.ours(name, R); L = {'ours': (O['fwd'], O['rev']), 'ours, not divided by the noise factor': tuple([dict(h, z=h['z'] * h['u']) for h in O[k]] for k in ('fwd', 'rev'))}
    for m, t in (('corr', 'KBMOD, default (sigma-G on)'), ('corrnosg', 'KBMOD, sigma-G off'), ('corrfine', 'KBMOD, default, speed step 0.07'), ('corrnosgfine', 'KBMOD, sigma-G off, speed step 0.07'), ('straight', 'KBMOD, default, straight lines on uncorrected images')):
        q = C.kb(name, R, 'clean', m)
        if 'fwd' in q and 'rev' in q and len(q['fwd_done']) == len(q['rev_done']):
            L[t] = q['fwd'], q['rev']
            if m == 'corrnosg': L['KBMOD, sigma-G off, ranked with our noise factor'] = factor(q['fwd'], Pf), factor(q['rev'], Pr)
    q = C.kb(name, R, 'diff', 'corr')
    if 'fwd' in q and 'rev' in q and len(q['fwd_done']) == len(q['rev_done']): L['KBMOD, default, simple difference images'] = q['fwd'], q['rev']
    sq = lambda o: int(min((o['x'] - R['x0']) // 256, 3) + 4 * min((o['y'] - R['y0']) // 256, 3)); s = np.array([sq(o) for o in I]); faint = V >= 21; r = np.random.default_rng(3); W = np.stack([np.bincount(r.integers(0, 16, 16), minlength=16) for _ in range(B)]); D = {}
    for k, (f, v) in L.items(): v = sorted(v, key=lambda h: -h['z']); D[k] = C.found(I, f), np.array([h['z'] for h in v]), np.array([sq(h) for h in v], int)
    out = dict(name=name, reversed_in_list={k: len(v[1]) for k, v in D.items()}, corner_share={k: f'{int((v[2][:20] == 0).sum())} of the {len(v[2][:20])} strongest reversed signals in square 0' for k, v in D.items()})
    for tag, keep in (('region', np.ones(16, bool)), ('region without square 0', np.arange(16) > 0)):
        out[tag] = {}; g = keep[s]
        for n in NS:
            T = {}; hit = {}
            for k, (z, zr, sr) in D.items():
                a = keep[sr]; t = lim(zr[a], np.ones(a.sum()), n); hit[k] = z >= t; T[k] = dict(limit=round(float(t), 2), **{str(v): int((hit[k] & g & (V == v)).sum()) for v in C.VS}, faint=int((hit[k] & g & faint).sum()))
            dr = {k: np.empty(B) for k in D}; dr22 = {k: np.empty(B) for k in D}
            for b in range(B):
                w = W[b] * keep; wf = w[s]
                for k, (z, zr, sr) in D.items(): h = z >= lim(zr[keep[sr]], w[sr[keep[sr]]], n); m = wf * faint; dr[k][b] = (m * h).sum() / m.sum(); m = wf * (V == 22); dr22[k][b] = (m * h).sum() / m.sum()
            for k in D:
                if k == 'ours': continue
                for q, S, m in (('ours_minus_this_faint', dr, faint & g), ('ours_minus_this_V22', dr22, (V == 22) & g)): T[k][q] = [round(100 * float(hit['ours'][m].mean() - hit[k][m].mean()), 1), *[round(100 * float(x), 1) for x in np.percentile(S['ours'] - S[k], [2.5, 97.5])]]
            T['n_faint'] = int((g & faint).sum()); out[tag][str(n)] = T
    json.dump(out, open(f'/opt/b/search/{name}/verdict.json', 'w'), indent=1); return out


if __name__ == '__main__':
    o = main(sys.argv[1]); print(o['reversed_in_list'], o['corner_share'])
    for t in ('region', 'region without square 0'):
        for n in NS:
            print(t, 'n', n)
            for k, v in o[t][str(n)].items(): print('   ', k, v)
