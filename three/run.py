"""python -m three.run prep SEC [_inj] | null NSETS SEED | plant | real
prep : clean, loose list, and for planted images the standard blind search
null : the real first-sector peaks against shifted places; results/three/null_SEED.json
plant: planted first-sector peaks at the true places; results/three/plant.json
real : the real peaks at the true places (only after the pass line is pushed); results/three/real.json"""
import sys, json, time, os, numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import get_context
R = Path('results/three'); W = {}; TOP = 30; J_ = [(19, 1, 4), (59, 1, 4), (73, 1, 3)]


def init(tag, order=(0, 1, 2)):
    from search import clib; clib.L.omp_set_num_threads(1)
    from three import joint3 as J; W['S'] = [J.Sector(J.FIELDS[k], tag) for k in order]


def judge(S, T, r, o2=(0, 0), o3=(0, 0)):
    """Adds what the later cuts need: segments of the later sectors, energy, direction."""
    from three import joint3 as J
    b, f, el = J.bound(T, r); r.update(bound=round(b, 3), forward=round(f, 3), el=el); off = [0, np.array(o2) * J.CELL, np.array(o3) * J.CELL]; r['segchi'] = []
    for k in (1, 2):
        z, a, sg, w = S[k].z(J.node(T, np.array([r['par']]), k) + off[k], seg=True); w = w[0]; e = z[0] * np.sqrt(w / w.sum()); g = w > .03 * w.sum(); r['segchi'].append([round(float((((sg[0] - e)**2)[g]).sum()), 1), int(g.sum())])
    return r


def one(a):
    h, sets, zmin = a
    from three import joint3 as J
    S = W['S']; t0 = time.time(); T = J.table(S, h); out = []
    if T is None: return dict(x=h['x'], y=h['y'], z=h['z'], res=[], note='no bound forward orbit')
    ce = J.cells(T); y2, y3 = [float(np.nanmedian(p[0][T['ok']][:, :, 0, 1])) for p in T['scan']]; n = []
    for s in sets:
        o2, o3 = (0, 0), (0, 0)
        if s is not None:       # sideways shift anywhere on the chip but at least 128 px, up to 160 px along the track; separately for each sector
            r = np.random.default_rng([s, int(h['x']), int(h['y'])]); o2, o3 = [(int(r.integers(-10, 11)), int(r.choice([q for q in range(-128, 129) if abs(q) >= 8 and 100 < y + 16 * q < 1948]))) for y in (y2, y3)]
        c, np_ = J.scan(S, T, ce, o2, o3, zmin=zmin, top=TOP); n.append(int(np_))
        for q in c:
            v = J.refine(S, T, q, o2, o3)
            if v['zj'] < 7.8 or min(v['z'][1:]) < 2.5: continue
            v = judge(S, T, v, o2, o3); v['set'] = s; v['o'] = [list(o2), list(o3)]; v['places'] = J.describe(S, T, v)['places']; v['delta'] = J.describe(S, T, v)['delta']; out.append(v)
    return dict(x=h['x'], y=h['y'], z=h['z'], pairs=float(np.mean(n)), reach=int((np.diff(ce[0][0]) > 0).sum()), res=out, seconds=time.time() - t0)


def peaks(tag): return [h for h in json.load(open(f'data/s0019_1_4/summary{tag}.json'))['fwd'] if h['good'] and h['z'] >= 6.0]


def go(tag, jobs, f, order=(0, 1, 2)):
    t0 = time.time(); out = []
    with ProcessPoolExecutor(4, mp_context=get_context('spawn'), initializer=init, initargs=(tag, order)) as p:
        for i, q in enumerate(as_completed([p.submit(one, j) for j in jobs])):
            out.append(q.result())
            if i % 10 == 9 or i == len(jobs) - 1: print(f'{time.time()-t0:.0f}s {i+1}/{len(jobs)}', flush=True); json.dump(out, open(R / f, 'w'), default=float)


if __name__ == '__main__':
    os.environ.setdefault('OMP_NUM_THREADS', '1'); m = sys.argv[1]
    if m == 'prep':
        from three.plant import FIELDS, name
        from three import lists
        from search import clean, stack
        f = [f for f in FIELDS if f[0] == int(sys.argv[2])][0]; tag = sys.argv[3] if len(sys.argv) > 3 else ''; d = Path(name(f))
        if not (d / 't_slow.json').exists() or not (d / f'N_slow{tag}.npy').exists(): clean.run(d, 'slow', 'cube_inj.npy' if tag else 'cube.npy', 4, tag)
        lists.run(d, tag)
        if tag: stack.run(d, 'slow', (1,), tag=tag)
    elif m == 'null': n, s = int(sys.argv[2]), int(sys.argv[3]); B = 50; go('', [(h, list(range(s + a, s + min(a + B, n))), 8.2) for a in range(0, n, B) for h in peaks('')], f'null_{s}.json')
    elif m == 'nullstart':      # shifted sets for the start from a later sector: SEC FROM TO
        sec, a0, a1 = map(int, sys.argv[2:5]); k = {59: 1, 73: 2}[sec]; H = [h for h in json.load(open(f'data/realfull_s{sec:04d}.json')) if h['good'] and h['z'] >= 6]; print(len(H), 'peaks', flush=True)
        go('', [(h, list(range(a, min(a + 50, a1))), 8.2) for a in range(a0, a1, 50) for h in H], f'null_s{sec}_{a0}.json', (k,) + tuple(i for i in range(3) if i != k))
    elif m == 'plant':      # real peaks in the planted images are left out
        T = json.load(open(R / 'truth_s0019.json')); go('_inj', [(h, [None], 8.2) for h in peaks('_inj') if any(np.hypot(h['x'] - t['x'], h['y'] - t['y']) < 3 and np.hypot(h['vx'] - t['vx'], h['vy'] - t['vy']) < .35 for t in T)], 'plant.json')
    elif m == 'plantdeep':      # first-sector peaks of z 5.0 to 6.0 that belong to a planted object (all others are left out)
        T = json.load(open(R / 'truth_s0019.json')); done = peaks('_inj'); H = [h for h in json.load(open('data/deep/summary_inj.json'))['fwd'] if h['good'] and h['z'] >= 5 and any(np.hypot(h['x'] - t['x'], h['y'] - t['y']) < 3 and np.hypot(h['vx'] - t['vx'], h['vy'] - t['vy']) < .35 for t in T) and not any(np.hypot(h['x'] - q['x'], h['y'] - q['y']) < 1.5 for q in done)]
        print(len(H), 'peaks', flush=True); go('_inj', [(h, [None], 8.2) for h in H], 'plantdeep.json')
    elif m == 'start':      # start from the peaks of a later sector instead; planted objects only
        k = {59: 1, 73: 2}[int(sys.argv[2])]; T = json.load(open(R / f'truth_s{int(sys.argv[2]):04d}.json')); d = f'data/s{J_[k][0]:04d}_{J_[k][1]}_{J_[k][2]}'; H = []
        F = set(json.load(open('data/found_first.json'))); T = [t for i, t in enumerate(T) if i not in F]      # objects already found from the first sector are left out
        full = json.load(open(f'data/blindfull_s{int(sys.argv[2]):04d}.json'))
        for h in full:
            if h['good'] and h['z'] >= 6 and any(np.hypot(h['x'] - t['x'], h['y'] - t['y']) < 3 and np.hypot(h['vx'] - t['vx'], h['vy'] - t['vy']) < .35 for t in T): H.append(h)
        print(len(H), 'peaks', flush=True); go('_inj', [(h, [None], 8.2) for h in H], f'start_{sys.argv[2]}.json', (k,) + tuple(i for i in range(3) if i != k))
    elif m == 'known':      # the two known answers only: peak 4 and 2010 WD81
        assert 'Entry 2' in open('THREE-SECTOR-RULES.md').read(); go('', [(h, [None], 8.2) for h in peaks('') if min(np.hypot(h['x'] - 71.9, h['y'] - 1900.3), np.hypot(h['x'] - 385.9, h['y'] - 1734.0)) < 2], 'known.json')
    elif m == 'real': assert 'Entry 2' in open('THREE-SECTOR-RULES.md').read(); go('', [(h, [None], 8.2) for h in peaks('')], 'real.json')
