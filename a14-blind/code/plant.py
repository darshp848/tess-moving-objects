"""220 planted objects (RULES.md): into the warps, before masking, background and star subtraction.  plant.py WORKDIR run K N FACTOR | plant.py WORKDIR sum FACTOR"""
import search as Z; from search import *
def truth():
    r = np.random.default_rng(2212); O = []
    for b in range(10):
        for sg in (-1, 1):
            for j in range(11): O.append(dict(batch=b, side=float(sg * (5 + .5 * b + 5 * j)), s=float(r.uniform(-75, 75)), t=float(np.clip(r.normal(), -1.5, 1.5))))
    return O
def one(q, L, O, fac, seed):
    F = Family(); out = None; r = np.random.default_rng(seed)
    for fn in q['files']:
        c = Z.QU[(q['id'], fn.split('/')[-1])]
        if 'err' in c: continue
        I = Image(*paths(fn, q)); ra, de = tracks(F, c['mid']); x, y, st = linpix(I, ra, de); f = 10**(-.4 * (q['m'] - 25)) * I.scale * (1 - share(q, L, I.exps)) * fac; A = np.zeros((len(O), len(TG), len(SG)), np.float32); w = A.copy(); g = float(I.h.get('CELL.GAIN', 1)); cx, cy = [[CubicSpline(TG, m) for m in [np.array([CubicSpline(SG, v[t])(0.) for t in range(len(TG))])]][0] for v in (x, y)]
        for b in range(10):
            d = I.raw.copy(); idx = [i for i, o in enumerate(O) if o['batch'] == b]
            for i in idx:
                o = O[i]; px, py = [float(CubicSpline(TG, [CubicSpline(SG, v[t])(o['s']) for t in range(len(TG))])(o['t'])) + e * o['side'] for v, e in ((x, st[0]), (y, st[1]))]; a, c_ = int(round(px)), int(round(py))
                if not (16 <= a < d.shape[1] - 16 and 16 <= c_ < d.shape[0] - 16): continue
                m = f * SH(I.E, (py - c_, px - a), order=3); d[c_-15:c_+16, a-15:a+16] += m + r.normal(size=m.shape) * np.sqrt(np.clip(m, 0, None) / g)
            I.finish(d)
            for i in idx: v = values(I, q, L, x, y, st, np.array([O[i]['side']])); A[i], w[i] = v[0][0], v[1][0]
        out = [A, w] if out is None else [np.where(out[1] > 0, out[0], A), np.where(out[1] > 0, out[1], w)]
    return out
if __name__ == '__main__':
    O = truth()
    if sys.argv[2] == 'run':
        k, n, fac = int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]); L, F, Z.QU = images(); ok = [(i, q) for i, q in enumerate(L) if any('err' not in Z.QU[(q['id'], f.split('/')[-1])] for f in q['files'])][k::n]; tot = {}
        for m, (i, q) in enumerate(ok):
            A, w = one(q, L, O, fac, 100 + i)
            for nm in ('clean', 'all'):
                if nm == 'clean' and q['id'] in FIVE: continue
                a = tot.setdefault(nm, [np.zeros(A.shape), np.zeros(A.shape), np.zeros(len(O))]); a[0] += A * w; a[1] += w; a[2] += w.max(axis=(1, 2))
            print(m + 1, 'of', len(ok), flush=True)
        np.savez(W + f'plant_{fac}_{k}.npz', **{f'{a}_{j}': tot[a][j] for a in tot for j in range(3)}); print('done')
    else:
        fac = float(sys.argv[3]); P = [np.load(W + f'plant_{fac}_{k}.npz') for k in range(4)]; J = json.load(open(HERE + '/sums.json')); R = {}
        for nm in ('clean', 'all'):
            a = [sum(p[f'{nm}_{j}'] for p in P if f'{nm}_{j}' in p.files) for j in range(3)]; lim = max(J[nm]['decoys_B']['limit_1_in_200'], sorted(J[nm]['decoys_A']['top'])[-2]); full = J[nm]['possible_height']**2; T = []
            for i, o in enumerate(O): h, s, t, b = peak(a[0][i], a[1][i], full); T.append(dict(**o, height=round(h, 2), found_s=s, found_t=t, brightness=round(b / 1., 3), place=abs(s - o['s']) <= 1, high=h > lim, bright=1 / 1.6 <= b / fac <= 1.6))
            for o in T: o['found'] = bool(o['place'] and o['high'] and o['bright']); o.update({k: bool(o[k]) for k in ('place', 'high', 'bright')})
            h = np.array([o['height'] for o in T if o['place']]); ds = np.array([o['found_s'] - o['s'] for o in T if o['place']]); b = np.array([o['brightness'] for o in T if o['place']]); R[nm] = dict(n=len(T), found=sum(o['found'] for o in T), place=sum(o['place'] for o in T), high=sum(o['high'] for o in T), bright=sum(o['bright'] for o in T), limit=lim, height_16_50_84=np.percentile(h, [16, 50, 84]).round(2).tolist(), brightness_16_50_84=np.percentile(b, [16, 50, 84]).round(3).tolist(), ds_mean=float(ds.mean()), ds_sd=float(ds.std()), objects=T); print(nm, fac, {k: v for k, v in R[nm].items() if k != 'objects'})
        json.dump(R, open(HERE + f'/planted_{fac}.json', 'w'), indent=0)
