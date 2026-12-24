"""Link the saved peak lists of all fields with each other, forward and reversed.

python -m methods.linkall MODE ZMIN file.json [more files or globs]       MODE fast or slow; files written by search.field
A pair is fitted only if the second peak lies in the region that bound orbits through the first one can reach. LINK: worker C's four
conditions and e < 0.9. The same is done with the reversed lists (velocity turned round): that count is the chance rate."""
import search, glob, json, os, sys, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from methods import forced
import link
from search import known
ECUT = .9


def field(r):
    s, c, k = r['sector'], r['cam'], r['ccd']; h = known.field(s, c, k); F = forced.Small(s, c, k, np.linspace(h['t0'] + .06, h['t1'] - .06, 200)); F.tref = r['tref']; return F


def cloud(a):
    T, jds = a; q, _ = link.predict(T, jds, n=150); return q


def reach(q, L):
    """Is line track L inside the cloud q (n, 2: ra, dec at its mid time)? Generous: nearest draw within 0.4 of the cloud's length + 0.3 deg."""
    if len(q) < 5: return False
    x = ((q[:, 0] - L['ra'] + 180) % 360 - 180) * np.cos(np.radians(L['dec'])); y = q[:, 1] - L['dec']; w = np.hypot(np.ptp(x), np.ptp(y)); return np.hypot(x, y).min() < .1 * w + .3


def one(p):
    f = link.fit(list(p)); return link.verdict(f) == 'LINK' and f['e'] < ECUT, None if f is None else {k: round(f[k], 3) for k in ('prob', 'a', 'e', 'i', 'q', 'r')}


def main(mode, zmin, files):
    R = [r for r in (json.load(open(f)) for f in files) if r.get('mode', 'fast') == mode and 'peaks' in r and 'sector' in r]; A = []; t0 = time.time()
    for r in R:
        F = field(r)
        for n in ('fwd', 'rev'):
            for h in r['peaks'][n]:
                if h['good'] and h['z'] >= zmin and 'tx' in h: A.append((n, (r['sector'], r['cam'], r['ccd']), forced.track(F, h, (6., 1.)), h))
    mid = lambda T: (T['line']['start'] + T['line']['stop']) / 2; ep = sorted({round(mid(a[2])) for a in A}); print(f'{len(R)} fields, {len(A)} peaks over {zmin}', flush=True)
    with ProcessPoolExecutor(int(os.environ.get('NP', 4))) as p:
        C = list(p.map(cloud, [(a[2], np.array(ep, float)) for a in A], chunksize=4)); print(f'clouds {time.time()-t0:.0f} s', flush=True); J = []
        for i, a in enumerate(A):
            for j in range(len(A)):
                b = A[j]
                if a[0] != b[0] or b[1][0] <= a[1][0]: continue
                k = ep.index(round(mid(b[2])))
                if reach(C[i][:, k] if len(C[i]) else C[i], b[2]['line']): J.append((i, j))
        S = list(p.map(one, [(A[i][2], A[j][2]) for i, j in J], chunksize=8))
    for n in ('fwd', 'rev'): print(n, 'pairs fitted', sum(A[i][0] == n for i, _ in J), 'links', sum(s[0] for s, (i, _) in zip(S, J) if A[i][0] == n))
    out = []
    for (ok, f), (i, j) in zip(S, J):
        if ok: a, b = A[i], A[j]; nm = [[o['name'] for o in q[3].get('known', [])][:1] for q in (a, b)]; o = dict(kind=a[0], first=[*a[1], round(a[3]['x']), round(a[3]['y']), round(a[3]['z'], 2)], second=[*b[1], round(b[3]['x']), round(b[3]['y']), round(b[3]['z'], 2)], **f, known=nm); out.append(o); print(o, flush=True)
    print(f'{time.time()-t0:.0f} s'); return out


if __name__ == '__main__': main(sys.argv[1], float(sys.argv[2]), [f for a in sys.argv[3:] for f in sorted(glob.glob(a))])
