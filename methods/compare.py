"""Recovery and reversed counts for one or more runs. python -m methods.compare INJ.json RUN[:N] ...   N = keep grid ranks < N"""
import search, json, sys, numpy as np
from pathlib import Path
from search import cuts, inject


def load(run, n=10**9, tag='_m'):
    P = [json.load(open(Path(run) / f'peaks_fast{tag}_{s}.json')) for s in ('fwd', 'rev')]
    for p in P:
        for v in p.values(): v['hits'] = [h for h in v['hits'] if h.get('rank', 0) < n and cuts.good(h)]
    return P


def uniq(peaks, thr, inj=(), tol=6.):
    """Distinct peaks above thr away from injected tracks: strongest first, others within tol px and 1 px/day are its copies."""
    H = sorted((h for v in peaks.values() for h in v['hits'] if h['z'] >= thr), key=lambda h: -h['z']); out = []
    for h in H:
        if all(np.hypot(h['x'] - o['x'], h['y'] - o['y']) > tol or np.hypot(h['vx'] - o['vx'], h['vy'] - o['vy']) > 1 for o in out): out.append(h)
    return out


def equal(fw_rev, k):
    """Threshold that leaves k distinct reversed peaks."""
    z = sorted((h['z'] for h in uniq(fw_rev, 5.)), reverse=True); return z[k] + 1e-3 if len(z) > k else 5.


def main(injf, runs):
    I = json.load(open(injf)); F = [o for o in I['faint'] if o['frac'] > .5]; B = {(int(o['x']) // 256, int(o['y']) // 256) for o in I['bright']}
    V = np.array([o['V'] for o in F]); R = np.array([o['rate'] for o in F]); near = np.array([(int(o['x']) // 256, int(o['y']) // 256) in B for o in F]); base = None
    for r in runs:
        n = 10**9
        if ':' in r: r, n = r.split(':'); n = int(n)
        fw, rv = load(r, n); thr = {'z7.5': 7.5, 'rev=10': equal(rv, 10), 'rev=3': equal(rv, 3)}
        print(f'\n{Path(r).name} top {n if n < 1e9 else "all"}: tiles {len(fw)}  reversed distinct >6 {len(uniq(rv,6))} >6.5 {len(uniq(rv,6.5))} >7 {len(uniq(rv,7))} >7.5 {len(uniq(rv,7.5))}')
        for k, t in thr.items():
            z = inject.match(F, fw, 'fast', t); ok = z > 0; f = lambda m: f'{ok[m].sum():3d}/{m.sum():3d}'
            print(f'  {k:7s} thr {t:.2f} all {f(V>0)} | V21-21.5 {f(V<21.5)} 21.5-22 {f((V>=21.5)&(V<22))} 22-22.5 {f(V>=22)} | rate 6-10 {f(R<10)} 10-14 {f((R>=10)&(R<14))} 14-18 {f(R>=14)} | bright tile {f(near)} other {f(~near)}')
    return


if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
