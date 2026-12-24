"""Does the fast screen + quick fit agree with link.fit? Simulated right and wrong pairs of tools/c/test_pairs.py, line tracks, 27 d to 5 yr."""
import sys, time, json, numpy as np
from multiprocessing import Pool
import desk; from desk import link
import test_pairs as tp


def one(j):
    seed, gap, wrong = j; rng = np.random.default_rng(seed); tb = tp.BASE + gap; n = tp.antisun(tp.BASE + (13 if gap < 100 else 0)); lat = np.radians(rng.choice([-1, 1]) * rng.uniform(6, 30)); pole = np.array([0, -np.sin(np.radians(23.44)), np.cos(np.radians(23.44))]); n = np.cos(lat) * n + np.sin(lat) * pole
    f = link.frame_at(np.degrees(np.arctan2(n[1], n[0])), np.degrees(np.arcsin(n[2] / np.linalg.norm(n)))); x, v = tp.random_object(rng, tp.BASE, f); a = tp.observe(x, v, tp.BASE, tp.BASE, 'line', 5., rng); g = tp.observe(x, v, tp.BASE, tb, 'points', 0., rng)['points'][2]
    if wrong: da, dd = rng.uniform(-3, 3, 2); f = link.frame_at(g[1] + da / np.cos(np.radians(g[2])), g[2] + dd); y, w = tp.random_object(rng, tb, f); b = tp.observe(y, w, tb, tb, 'line', 5., rng)
    else: b = tp.observe(x, v, tp.BASE, tb, 'line', 5., rng)
    t0 = time.time(); S = desk.Src(a, {1: (b['line']['start'], b['line']['stop'])}); t1 = time.time(); F = link.frame_at(g[1], g[2]); at = S.at(1, F); W = desk.precision(at, (5., .7)); L = {k: np.atleast_1d(q) for k, q in b['line'].items()}; c = desk.chi(at, W, desk.obs(L, F))[0]; k = np.argsort(c); q = desk.quick(S, b, at[0][k]) if c[k[0]] < desk.LIM else None; t2 = time.time()
    full = link.fit([a, b]); return dict(gap=gap, wrong=wrong, screen=float(c[k[0]]), quick=link.verdict(q), qc=q and q['chi2'], full=link.verdict(full), fc=full and full['chi2'], t=[t1 - t0, t2 - t1, time.time() - t2], r=float(np.linalg.norm(x)))


if __name__ == '__main__':
    N = int(sys.argv[1]); J = [(i + 10**5 * a + 10**6 * w, g, w) for a, g in enumerate((27., 735., 1465., 2200.)) for w in (0, 1) for i in range(N * (1 + 2 * w))]; t = time.time()
    with Pool(4) as p: R = p.map(one, J, chunksize=4)
    for g in (27., 735., 1465., 2200.):
        for w in (0, 1):
            q = [r for r in R if r['gap'] == g and r['wrong'] == w]; full = [r for r in q if r['full'] == 'LINK']; print(f"gap {g:5.0f} {'wrong' if w else 'right'} n {len(q)} full links {len(full)} quick links {sum(r['quick'] == 'LINK' for r in q)} full but not quick {sum(r['quick'] != 'LINK' for r in full)} passed screen {sum(r['screen'] < desk.LIM for r in q)}; worst screen chi2 of a full link {max([r['screen'] for r in full], default=0):.1f}")
    print('mean seconds grid, screen+quick, full', np.mean([r['t'] for r in R], 0).round(3), 'total %.0f s' % (time.time() - t)); print([(r['gap'], round(r['r'], 1), round(r['screen']), r['quick'], round(r['qc'] or -1, 1), round(r['fc'], 1)) for r in R if r['full'] == 'LINK' and r['quick'] != 'LINK'][:12])
