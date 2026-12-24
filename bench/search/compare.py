"""Compare our search and KBMOD at equal reversed counts.  usage: compare.py NAME   (ours-venv, TESS_FAST=1)
Rules fixed 24 December 2026 22:10 UTC before any recovery was looked at: see README.md."""
import sys, json, os, numpy as np
sys.path.insert(0, '/opt/b/ours')
from search import report, stack, geom, fast, inject, cuts, clean
NSET = (0, 1, 2, 5, 10, 20); PRIMARY = 2; USUAL = dict(ours=7.5); VS = (20., 21., 22., 22.5)


def region(name): return json.load(open(f'/opt/b/data/{name}/region.json'))
def inside(h, R, m=0): return R['x0'] - m <= h['x'] < R['x0'] + R['side'] + m and R['y0'] - m <= h['y'] < R['y0'] + R['side'] + m


def ours(name, R):
    """Final list (cuts, duplicates, local S/N): forward from the cube with fakes, reversed from both cubes."""
    d = f'/opt/b/ours/data/{name}'; L = {}
    for key, tag, s in (('fwd', '_inj', 1), ('rev', '', -1), ('rev_inj', '_inj', -1)):
        F = stack.Field(d, 'slow', tag); P = json.load(open(f'{d}/peaks_slow{tag}_{"fwd" if s > 0 else "rev"}.json')); H = report.localise(F, report.dedupe(F, P, s, 5.5), s); T9 = report.tracks_of(F, H, s)
        L[key] = [dict({k: h[k] for k in ('x', 'y', 'vx', 'vy', 'z', 'tx', 'ty', 'u', 'delta', 'va', 'vb')}, p9=p.tolist()) for h, p in zip(H, T9) if h['good'] and inside(h, R)]
        L[key + '_nocuts'] = [dict(x=h['x'], y=h['y'], vx=h['vx'], vy=h['vy'], z=h['z'], delta=h['delta'], va=h['va'], vb=h['vb'], tx=h['tx'], ty=h['ty'], u=h['u'], p9=p.tolist()) for h, p in zip(H, T9) if inside(h, R)]
    return L


def merge(H):
    """One entry per signal over tiles and guessed distances: the rule of our own list (6 px at two or more of nine times)."""
    H = sorted(H, key=lambda h: -h['z']); return [H[i] for i in fast.unique_tracks(np.array([h['p9'] for h in H]).reshape(-1, 9, 2))] if H else []


def kb(name, R, inp, mode):
    L = {}
    for key, i, s in (('fwd', inp + '_inj', 'fwd'), ('rev', inp, 'rev'), ('rev_inj', inp + '_inj', 'rev')):
        f = f'/opt/b/search/{name}/kbf_{i}_{mode}_{s}.json'
        if not os.path.exists(f): continue
        q = json.load(open(f)); lo, hi = geom.RANGES['slow']['rate']; L[key] = [h for h in merge(q['hits']) if inside(h, R)]; L[key + '_done'] = q['done']; L[key + '_times'] = q['times']
    return L


def limit(rev, n):
    z = sorted([h['z'] for h in rev], reverse=True); return float(np.nextafter(z[n], 99)) if len(z) > n else (min(z) if z else 0.)


def boot(a, b, n=20000, seed=5):
    d = np.asarray(a, float) - np.asarray(b, float); r = np.random.default_rng(seed); m = d[r.integers(0, len(d), (n, len(d)))].mean(1); return [round(float(d.mean()) * 100, 1), *[round(float(v) * 100, 1) for v in np.percentile(m, [2.5, 97.5])]]


def mcnemar(a, b):
    from scipy.stats import binomtest
    a, b = np.asarray(a, bool), np.asarray(b, bool); p, q = int((a & ~b).sum()), int((b & ~a).sum()); return p, q, float(binomtest(p, p + q).pvalue) if p + q else 1.


def found(objs, L): return inject.match(objs, {'a': dict(hits=L)}, 'slow', 0.)


def table(I, z, thr): V = np.array([o['V'] for o in I]); return {str(v): int((z[V == v] >= thr).sum()) for v in VS} | {'21-22.5': int((z[V >= 21] >= thr).sum()), 'all': int((z >= thr).sum())}


def known(name, tref):
    """Known objects as fake-like entries: place at tref and mean speed over the sector."""
    out = []
    for o in json.load(open(f'/opt/b/data/{name}/known.json'))['objects']:
        if not o['in_region']: continue
        out.append(dict(name=o['name'], V=o['V'], r=o['r_au'], x=o['xref'], y=o['yref'], vx=o['vx'], vy=o['vy']))
    return out


def main(name):
    R = region(name); I = json.load(open(f'/opt/b/data/{name}/fakes.json')); K = known(name, I['tref']); I = I['fakes']; A = dict(ours=ours(name, R)); V = np.array([o['V'] for o in I])
    for inp in ('clean', 'diff'):
        for mode in ('corr', 'straight', 'corrnosg', 'corrfine', 'corrnosgfine'):
            q = kb(name, R, inp, mode)
            if 'fwd' in q and 'rev' in q: A[f'kbmod_{inp}_{mode}'] = q
    out = dict(name=name, n_fakes=len(I), known_in_region=len(K), programs={}); Z = {}
    for p, L in A.items():
        z = Z[p] = found(I, L['fwd']); zk = found(K, L['fwd']); lim = {n: limit(L['rev'], n) for n in NSET}; us = USUAL.get(p, 10.)
        out['programs'][p] = dict(complete={k: len(L[k]) for k in L if k.endswith('_done')}, limits={str(n): round(v, 3) for n, v in lim.items()}, n_rev_list=len(L['rev']), lowest_rev=min([h['z'] for h in L['rev']], default=None), equal={str(n): table(I, z, lim[n]) for n in NSET}, usual=dict(thr=us, rev=sum(h['z'] >= us for h in L['rev']), found=table(I, z, us)),
            rev_with_fakes={str(n): sum(h['z'] >= lim[n] for h in L['rev_inj']) for n in NSET} if 'rev_inj' in L else None, known={o['name']: dict(V=o['V'], z=round(float(q), 2), found_at_primary=bool(q >= lim[PRIMARY])) for o, q in zip(K, zk)}, z_each=[round(float(v), 2) for v in z],
            other_fwd={str(n): sum(h['z'] >= lim[n] and not near(h, I + K) for h in L['fwd']) for n in NSET})
    out['paired'] = {}
    for p in A:
        if p == 'ours': continue
        q = {}
        for n in NSET:
            a, b = Z['ours'] >= limit(A['ours']['rev'], n), Z[p] >= limit(A[p]['rev'], n); s = V >= 21; e = V == 22
            q[str(n)] = dict(all_21_225=boot(a[s], b[s]), mcnemar_21_225=mcnemar(a[s], b[s]), V22=boot(a[e], b[e]), mcnemar_V22=mcnemar(a[e], b[e]))
        both = (Z['ours'] > 0) & (Z[p] > 0); q['ratio_z_over_primary_limit'] = round(float(np.median((Z['ours'][both] / limit(A['ours']['rev'], PRIMARY)) / (Z[p][both] / limit(A[p]['rev'], PRIMARY)))), 3); q['median_ratio_lh_to_z'] = round(float(np.median(Z[p][both] / Z['ours'][both])), 3); q['n_both'] = int(both.sum()); out['paired'][p] = q
    json.dump(out, open(f'/opt/b/search/{name}/compare.json', 'w'), indent=1, default=float); return out, A, I, K, Z


def near(h, O, r=8, v=.8): return any(np.hypot(h['x'] - o['x'], h['y'] - o['y']) < r and np.hypot(h['vx'] - o['vx'], h['vy'] - o['vy']) < v for o in O)


if __name__ == '__main__':
    o, *_ = main(sys.argv[1])
    for p, q in o['programs'].items(): print(p, 'limits', q['limits'], '\n   equal', q['equal'], '\n   usual', q['usual'], '\n   other fwd', q['other_fwd'], 'rev with fakes', q['rev_with_fakes'], '\n   known', q['known'])
    print(json.dumps(o['paired'], default=float))
