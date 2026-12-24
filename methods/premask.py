"""Mask bright movers before the star fit: S/N and noise inside the blocks that a comet crosses, and in the others.
python -m methods.premask DIR name=opt:val,... """
import search, json, sys, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from search import clean, geom, stack
from search.clib import direct
from search.known import load_known


def job(a):
    d, y, c, tag, bins = a; clean.CFG['fast'].update(c); clean.work((d, y, 'fast', tag, bins, 'cube_t.npy'))


if __name__ == '__main__':
    d = Path(sys.argv[1]); meta = json.load(open(d / 'meta.json')); b = meta['bins']; bins = clean.groups(meta, 1); L = json.load(open(d / 'inj_t.json')); tr = (b[0]['btjd'] + b[-1]['btjd']) / 2; rows = (512, 640, 128)
    C = [np.array(o['track'], float) for o in load_known(meta['sector'], meta['cam'], meta['ccd']) if o['V'] < 14 and o['rate_px_day'] > 20 and len(o.get('track', [])) > 1]; print('movers brighter than V 14:', len(C))
    hit = np.zeros((16, 16), bool)
    for c in C:
        t = np.linspace(c[0, 0], c[-1, 0], 4000); x, y = np.interp(t, c[:, 0], c[:, 1]), np.interp(t, c[:, 0], c[:, 2]); k = (x > 0) & (x < 2047) & (y > 0) & (y < 2047); hit[(y[k] // 128).astype(int), (x[k] // 128).astype(int)] = True
    base = None
    for a in sys.argv[2:]:
        name, _, r = a.partition('='); c = {k: float(v) for k, v in (z.split(':') for z in r.split(',') if z)}; t0 = time.time()
        for q in 'ND': np.lib.format.open_memmap(d / f'{q}_fast_t.npy', mode='w+', dtype='i1', shape=(len(bins), 2048, 2048))
        np.lib.format.open_memmap(d / 'norm_fast_t.npy', mode='w+', dtype='f4', shape=(16, 16))
        with ProcessPoolExecutor(3) as p: list(p.map(job, [(str(d), y, c, '_t', bins) for y in rows]))
        F = stack.Field(d, 'fast', '_t'); rg = np.random.default_rng(1); out = {True: [], False: []}; no = {True: [], False: []}; drop = {True: [], False: []}
        for y0 in rows:
            for bx in range(16): drop[bool(hit[y0 // 128, bx])].append((F.D[:, y0 + 8:y0 + 120:16, bx * 128 + 8:bx * 128 + 120:16].max((1, 2)) == 0).mean())
        for o in L:
            T = q = None
            for y0 in rows:
                if abs(o['y'] - y0 - 64) > 300: continue
                if q is None: T = geom.Tile(F.w, o['x'], o['y'], F.t, F.obs, tr); q = T.path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']]
                h = hit[y0 // 128, np.clip(q[:, 0] // 128, 0, 15).astype(int)]; iy = (q[:, 1] > y0 + 1) & (q[:, 1] < y0 + 126) & (q[:, 0] > 1) & (q[:, 0] < 2046)
                for w in (True, False):
                    i = iy & (h == w)
                    if i.mean() < .25: continue
                    dy = np.r_[0, rg.uniform(y0 + 2, y0 + 125, 30) - q[i, 1].mean()]; dx = np.r_[0, rg.uniform(-12, 12, 30)]; Q = q[None] + np.c_[dx, dy][:, None]; Q[:, ~i] = -99; e = (abs(dy) > 6) | (np.arange(31) == 0)
                    A, W = direct(F.N, F.D, Q[..., 0], Q[..., 1], F.g, 8, clean.UN, clean.UD); z = A.sum(1) / np.sqrt(np.maximum(W.sum(1), 1)); out[w].append((z[0] / np.sqrt(i.mean()), W[0].sum())); no[w] += list(z[1:][e[1:] & (W[1:].sum(1) > 25)])
        R = {}
        for w in (True, False):
            n = np.array(no[w]); m = np.median(n); sd = 1.4826 * np.median(abs(n - m)); R[w] = (np.array(out[w])[:, 0] - m) / sd; k = R[w] / (base or R)[w]
            print(f"{name:14s} {'comet blocks' if w else 'other blocks'} pieces {len(R[w])} median S/N {np.median(R[w]):.2f} ratio to first {np.median(k):.3f}+-{k.std()/np.sqrt(len(k)):.3f} noise {sd:.2f} beyond 4: {(abs(n-m)>4*sd).mean()*1e3:.2f}e-3 beyond 5: {(abs(n-m)>5*sd).mean()*1e3:.2f}e-3 bins dropped {np.mean(drop[w])*100:.1f}%", f'{time.time()-t0:.0f} s' if w else '', flush=True)
        base = base or R
