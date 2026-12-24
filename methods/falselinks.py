"""False links to expect from linkall over a set of fields: every peak keeps its speed and shape but is put at a random place of its
own CCD; the same linking is run. python -m methods.falselinks MODE ZMIN NSETS files..."""
import search, glob, json, os, sys, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from methods import forced, linkall as L

if __name__ == '__main__':
    mode, zmin, n = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); files = [f for a in sys.argv[4:] for f in sorted(glob.glob(a))]; R = {}
    for f in files:
        r = json.load(open(f))
        if r.get('mode', 'fast') == mode and 'peaks' in r and 'sector' in r: R[r['sector'], r['cam'], r['ccd']] = r
    R = list(R.values()); F = [L.field(r) for r in R]; g = np.random.default_rng(4); t0 = time.time(); tot = []; pairs = []
    with ProcessPoolExecutor(int(os.environ.get('NP', 3))) as p:
        for s in range(n):
            A = []
            for r, f in zip(R, F):
                for h in r['peaks']['fwd'] + r['peaks']['rev']:           # both lists: noise peaks of either direction, forward velocity
                    if h['good'] and h['z'] >= zmin and 'tx' in h and not h.get('known') and h['z'] < 15:
                        x, y = g.uniform(5, 2042, 2); q = dict(h, x=x, y=y, tx=int(x) // 256 * 256, ty=int(y) // 256 * 256); A.append((f.meta['sector'], forced.track(f, q, (6., 1.)), h['z']))
            mid = lambda T: (T['line']['start'] + T['line']['stop']) / 2; ep = sorted({round(mid(a[1])) for a in A}); C = list(p.map(L.cloud, [(a[1], np.array(ep, float)) for a in A], chunksize=4)); J = [(i, j) for i, a in enumerate(A) for j, b in enumerate(A) if b[0] > a[0] and len(C[i]) and L.reach(C[i][:, ep.index(round(mid(b[1])))], b[1]['line'])]; S = list(p.map(L.one, [(A[i][1], A[j][1]) for i, j in J], chunksize=8)); ok = [(i, j, q[1]) for (i, j), q in zip(J, S) if q[0]]; tot.append(len(ok)); pairs.append(len(J))
            if s == 0: print(len(R), 'fields', len(A), 'peaks', flush=True)
            for i, j, q in ok[:3]: print('   set', s, 'S', A[i][0], round(A[i][2], 1), 'S', A[j][0], round(A[j][2], 1), q, flush=True)
    m = np.mean(tot) / 4; print(f'{mode} over {zmin}: {n} sets, pairs fitted per set {np.mean(pairs):.0f}, links {sum(tot)}, per set {np.mean(tot):.2f}. The sets hold both lists, so twice the noise peaks: expected false links in the real lists about {m:.2f} (a quarter), 95% upper about {(sum(tot) + 2 * np.sqrt(sum(tot)) + 2) / n / 4:.2f}; {time.time()-t0:.0f} s')
