"""Join two chips on one pixel grid.

The grid ("v" pixels) is the pixel grid of the chip on the west side (A, e.g. chip 3), continued over the gap; v = x_A - OX.
Chip A is copied, chip B is interpolated onto the grid (cubic for the matched-filter sum, linear for its variance) with
the WCS of both chips. The gap has zero weight. The result looks like one field to search/stack.py, which is used unchanged.
Layout in v: chip A strip 256..767, gap about 768..885, chip B strip about 886..1397."""
import json, time, numpy as np
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from scipy.ndimage import map_coordinates, spline_filter
from astropy.io import fits
from search import clean as C
from search.load import get_wcs
OX = 1280; EDGE = 768; BLK = 128; TILES = [(x, y) for y in range(0, 2048, 256) for x in (443, 699, 955)]
ROOT = Path(__file__).resolve().parent.parent / 'data' / 'gap'


def vheader(ma):
    h = fits.Header.fromstring(ma['wcs'], sep='\n'); h['CRPIX1'] -= OX; return h.tostring(sep='\n')


def v2b(meta, mb):
    """Function: v pixel -> pixel on chip B (NaN-free polynomial fit, checked against the two WCS)."""
    wa, wb = get_wcs(meta), get_wcs(mb); X, Y = [a.ravel() for a in np.meshgrid(np.linspace(860, 1420, 25), np.linspace(-10, 2058, 60))]
    P = wb.all_world2pix(wa.all_pix2world(np.c_[X, Y], 0), 0)
    def bas(x, y):
        x = (np.asarray(x, float) - 1140) / 300; y = (np.asarray(y, float) - 1024) / 1024; return np.stack([x**i * y**j for i in range(6) for j in range(6 - i)], -1)
    c = np.linalg.lstsq(bas(X, Y), P - np.c_[X, Y], rcond=None)[0]; err = np.abs(bas(X, Y) @ c - (P - np.c_[X, Y])).max()
    f = lambda x, y: np.moveaxis(bas(x, y) @ c, -1, 0) + np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)))
    f.err = err; f.shift = (P - np.c_[X, Y]).min(0).round(1).tolist() + (P - np.c_[X, Y]).max(0).round(1).tolist(); return f


_g = {}


def job(a):
    out, da, db, ka, kb, tag, y0 = a; meta = json.load(open(Path(out) / 'meta.json')); ma, mb = [json.load(open(Path(d) / 'meta.json')) for d in (da, db)]
    T = len(ka); y1 = y0 + BLK; n = np.zeros((T, BLK, 1408), 'f4'); v = np.zeros_like(n); A = [np.load(Path(d) / f'{q}{tag}.npy', mmap_mode='r') for d in (da, db) for q in 'nd']
    s0, s1 = ma['strip']; n[:, :, s0 - OX:s1 - OX] = A[0][:, y0:y1][ka]; v[:, :, s0 - OX:s1 - OX] = A[1][:, y0:y1][ka]
    f = v2b(meta, mb); xx, yy = np.meshgrid(np.arange(870, 1408), np.arange(y0, y1)); px, py = f(xx, yy); b0, b1 = mb['strip']; ya, yb = max(0, y0 - 24), min(2048, y1 + 24)
    ok = (px >= b0) & (px <= b1 - 1) & (py >= 0) & (py <= 2047); co = [py - ya, px - b0]
    NB = np.array(A[2][:, ya:yb]).astype('f4'); DB = np.array(A[3][:, ya:yb]).astype('f4')
    for i, k in enumerate(kb):
        d = map_coordinates(DB[k], co, order=1, mode='nearest') * ok; z = map_coordinates(spline_filter(NB[k], 3, output='f4'), co, order=3, prefilter=False, mode='nearest') * ok
        full = map_coordinates((DB[k] > 0).astype('f4'), co, order=1, mode='nearest') > .999; z[~full] = 0; d[~full] = 0; n[i, :, 870:] = z; v[i, :, 870:] = d
    N = np.lib.format.open_memmap(Path(out) / f'N_fast{tag}.npy', mode='r+'); D = np.lib.format.open_memmap(Path(out) / f'D_fast{tag}.npy', mode='r+'); G = np.lib.format.open_memmap(Path(out) / f'norm_fast{tag}.npy', mode='r+')
    for x0 in range(256, 1408, BLK):
        q = v[:, :, x0:x0 + BLK]; p = q[:, ::3, ::3]; g = max(float(np.median(p[p > 0])), 1e-9) if (p > 0).any() else 1.; G[y0 // BLK, x0 // BLK] = g
        N[:, y0:y1, x0:x0 + BLK] = np.rint(np.clip(n[:, :, x0:x0 + BLK] / np.sqrt(g) * C.UN, -127, 127)).astype('i1'); D[:, y0:y1, x0:x0 + BLK] = np.rint(np.clip(q / g * C.UD, 0, 127)).astype('i1')
    return y0


def setup(sec, cam, a, b):
    """Directory of the joined field with its time axis; bins present on both chips."""
    da, db = [ROOT / f's{sec:04}_{cam}_{k}' for k in (a, b)]; o = ROOT / f's{sec:04}_{cam}_{a}{b}'; o.mkdir(exist_ok=True); ma, mb = [json.load(open(d / 'meta.json')) for d in (da, db)]
    ia, ib = [{q['bin']: i for i, q in enumerate(m['bins'])} for m in (ma, mb)]; s = sorted(set(ia) & set(ib)); ka, kb = [ia[k] for k in s], [ib[k] for k in s]
    meta = dict(sector=sec, cam=cam, ccd=a, ccdb=b, hours=1.0, frames=ma['frames'], bins=[ma['bins'][i] for i in ka], wcs=vheader(ma)); json.dump(meta, open(o / 'meta.json', 'w')); json.dump([q['btjd'] for q in meta['bins']], open(o / 't_fast.json', 'w'))
    dt = max(abs(ma['bins'][i]['btjd'] - mb['bins'][j]['btjd']) for i, j in zip(ka, kb)) * 86400; f = v2b(meta, mb); print(f"{o.name}: {len(s)} common bins of {len(ia)} and {len(ib)}, largest time difference {dt:.0f} s; v -> B fit error {f.err:.4f} px, shift from/to {f.shift}", flush=True)
    if not (o / 'ref.npy').exists():
        R = np.zeros((2048, 2048), 'f4'); ra, rb = np.load(da / 'ref.npy'), np.load(db / 'ref.npy'); R[:, :EDGE] = ra[:, OX:2048]; yy, xx = np.mgrid[0:2048, 870:2048]; p = f(np.minimum(xx, 1420), yy); R[:, 870:] = map_coordinates(rb, [p[1], p[0]], order=1, cval=0) * (xx < 1420); np.save(o / 'ref.npy', R)
    return o, da, db, ka, kb


def run(sec, cam, a, b, tag='', procs=4):
    t0 = time.time(); o, da, db, ka, kb = setup(sec, cam, a, b); T = len(ka)
    for q in 'ND': np.lib.format.open_memmap(o / f'{q}_fast{tag}.npy', mode='w+', dtype='i1', shape=(T, 2048, 2048))
    np.lib.format.open_memmap(o / f'norm_fast{tag}.npy', mode='w+', dtype='f4', shape=(16, 16))
    with ProcessPoolExecutor(procs) as p: list(p.map(job, [(str(o), str(da), str(db), ka, kb, tag, y) for y in range(0, 2048, BLK)]))
    print(f'joined {o.name}{tag} {time.time()-t0:.0f}s', flush=True); return o
