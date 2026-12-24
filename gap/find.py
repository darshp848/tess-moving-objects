"""Search of a joined field and the list of crossing tracks.  Grid, refinement and noise scale: search/stack.py, unchanged."""
import json, time, shutil, numpy as np
from pathlib import Path
from search import stack, geom, cuts, report, clean as C
from search.clib import direct
from . import mosaic as M
ZT, ZC = 8.0, 3.0            # pass line: joined S/N, S/N on each chip
CUT = dict(nseg=3)           # the gap empties up to 5 of the 8 time segments, so 3 filled ones are enough (survey: 4)


def chips(F, h, sign=1):
    """S/N on each chip along the track, in the same unit as z, and the share of the weight on each."""
    T = F.tile_of(h); q = sign * T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; A = q[:, 0] < M.EDGE + 40
    P = np.repeat(q[None], 2, 0); P[0, ~A] = -99; P[1, A] = -99; a, w = direct(F.N, F.D, P[:, :, 0], P[:, :, 1], F.g, 8, C.UN, C.UD)
    n, w = a.sum(1), w.sum(1); f = max(1., h.get('rough', 1) / 1.15); return (n / np.sqrt(np.maximum(w, 1)) / h['u'] / f).round(2).tolist(), (w / max(w.sum(), 1)).round(3).tolist()


def table(d, tag='', sign=1, zmin=6.0, cut=CUT, inside=True):
    F = stack.Field(d, 'fast', tag); P = json.load(open(Path(d) / f'peaks_fast{tag}_{"fwd" if sign > 0 else "rev"}.json'))
    H = [dict(h, tile=k, good=bool(cuts.good(h, **cut)), **cuts.stats(h)) for k, v in P.items() for h in v['hits'] if h['z'] >= zmin]; H.sort(key=lambda h: (not h['good'], -h['z']))
    X = report.tracks_of(F, H, sign); keep = []
    for i in range(len(H)):
        if not any((np.hypot(*(X[i] - X[j]).T) < 6).sum() >= 2 for j in keep): keep.append(i)
    H = report.localise(F, [H[i] for i in keep], sign)
    for h in H:
        h['chip'], h['share'] = chips(F, h, sign); h['strip'] = bool(M.EDGE - 250 <= h['x'] <= 886 + 250)
        h['cross'] = bool(h['good'] and h['strip'] and min(h['chip']) >= ZC and min(h['share']) > 0)
    return sorted(H, key=lambda h: -h['z'])


def search(d, tag='', signs=(1, -1), procs=4): return stack.run(d, 'fast', signs=signs, only=M.TILES, tag=tag, procs=procs)


def one_chip(d, tag, which):
    """Copy of the joined cube with one chip emptied: what the survey's rule sees."""
    d = Path(d); t2 = f'{tag}_only{which}'
    for q in 'ND':
        A = np.load(d / f'{q}_fast{tag}.npy', mmap_mode='r'); B = np.lib.format.open_memmap(d / f'{q}_fast{t2}.npy', mode='w+', dtype='i1', shape=A.shape); s = slice(256, 768) if which == 'A' else slice(880, 1408)
        for lo in range(0, len(A), 32): B[lo:lo + 32, :, s] = A[lo:lo + 32, :, s]
    shutil.copy(d / f'norm_fast{tag}.npy', d / f'norm_fast{t2}.npy'); return t2


def path_of(d, name):
    """Catalogued path of one object in v pixels at the bin times (NaN off the chips)."""
    from search.load import get_wcs
    F = stack.Field(d, 'fast'); m = F.meta; mb = json.load(open(M.ROOT / f"s{m['sector']:04}_{m['cam']}_{m['ccdb']}" / 'meta.json')); wa, wb = get_wcs(m), get_wcs(mb); out = np.full((len(F.t), 2), np.nan)
    for k, own in ((m['ccd'], 1), (m['ccdb'], 0)):
        for z in json.load(open(M.ROOT.parent.parent / 'known' / f"s{m['sector']:04}_c{m['cam']}_ccd{k}.json")):
            if name not in z['name'] or len(z.get('track', [])) < 2: continue
            A = np.array(z['track']); q = np.c_[[np.interp(F.t, A[:, 0], A[:, j], np.nan, np.nan) for j in (1, 2)]].T; ok = np.isfinite(q[:, 0]); out[ok] = q[ok] - [M.OX, 0] if own else wa.all_world2pix(wb.all_pix2world(q[ok], 0), 0, quiet=True)
    return out


CUTOUT = {8: 'C/2006 S3', 33: '2008 FC76'}      # known crossing objects, cut out of the shuffled copies only


def shuffle(d, tag, seed):
    """Blocks of time in a new order; motion inside a block is kept (design of review/reversed/shuffle.py on fable-review)."""
    d = Path(d); rng = np.random.default_rng(seed); T = len(json.load(open(d / 't_fast.json'))); G = 8
    while True:
        p = rng.permutation(G)
        if not (p == np.arange(G)).any() and not (np.abs(np.diff(p)) == 1).any(): break
    n = T // G; src = np.arange(T)
    for i in range(G): src[i * n:(i + 1) * n] = np.arange(p[i] * n, (p[i] + 1) * n)
    assert len(np.unique(src)) == T
    for q in 'ND':
        A = np.load(d / f'{q}_fast.npy', mmap_mode='r'); B = np.lib.format.open_memmap(d / f'{q}_fast{tag}.npy', mode='w+', dtype='i1', shape=A.shape)
        for lo in range(0, T, 32): B[lo:lo + 32, :, 256:1408] = np.stack([A[s, :, 256:1408] for s in src[lo:lo + 32]])
    sec = json.load(open(d / 'meta.json'))['sector']
    if sec in CUTOUT:
        P = path_of(d, CUTOUT[sec])
        for q in 'ND':
            B = np.lib.format.open_memmap(d / f'{q}_fast{tag}.npy', mode='r+')
            for i, k in enumerate(src):
                if np.isfinite(P[k, 0]):
                    x, y = np.rint(P[k]).astype(int); y0, y1, x0, x1 = max(y - 10, 0), y + 11, max(x - 10, 0), x + 11; yy, xx = np.ogrid[y0:min(y1, 2048), x0:x1]; Z = B[i, y0:y1, x0:x1]; Z[(xx - x)**2 + (yy - y)**2 <= 100] = 0
    shutil.copy(d / 'norm_fast.npy', d / f'norm_fast{tag}.npy'); return p.tolist()


def drop(d, tag):
    for q in Path(d).glob(f'[ND]_fast{tag}.npy'): q.unlink()


def match(inj, H, tx=3., tv=.35):
    P = np.array([[h['x'], h['y'], h['vx'], h['vy'], h['z']] for h in H]).reshape(-1, 5)
    out = []
    for o in inj:
        k = (np.hypot(P[:, 0] - o['x'], P[:, 1] - o['y']) < tx) & (np.hypot(P[:, 2] - o['vx'], P[:, 3] - o['vy']) < tv); out.append(float(P[k, 4].max()) if k.any() else 0.)
    return np.array(out)
