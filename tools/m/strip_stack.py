"""Stack a strip from strip.py along a pipeline track. Star subtraction: running median in time, leaving out the time around each frame.
  strip_stack.py NAME STRIP.npz MODE X Y OUT.png [sign]          run in the CODE worktree; the peak nearest to X, Y of results/part-b is used"""
import json, sys, numpy as np
sys.path.insert(0, '.')
from search import geom, load
from scipy.ndimage import map_coordinates, median_filter
name, f, mode, X, Y, out = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]; sign = int(sys.argv[7]) if len(sys.argv) > 7 else 1; R = 28
r = json.load(open(f'results/part-b/{name}{"" if mode == "fast" else "_slow"}.json')); h = min(r['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - X, h['y'] - Y)); meta = json.load(open(f'data/small/{name}/meta.json'))
Z = np.load(f); A = Z['A']; t = Z['t'] + .5 * np.median(np.diff(Z['t'])) / 3 + .0045; y0, x0 = int(Z['y0']), int(Z['x0'])       # middle of the exposure, about 6.5 min to the barycentre
b = np.array([q['btjd'] for q in meta['bins']]); keep = np.min(abs(t[:, None] - b), 1) < .05; A = A[keep]; t = t[keep]                 # frames the pipeline dropped with a flag go out
A -= np.median(A[:, ::3, ::3], (1, 2), keepdims=True); node = np.arange(t[0], t[-1] + .25, .25); D = np.full_like(A, np.nan)
for n in node:                                         # star level: median of frames 0.7 to 3 days away on either side, one template for each quarter of a day
    k = np.where((t >= n - .125) & (t < n + .125))[0]; q = np.where((abs(t - n) > .8) & (abs(t - n) < 3))[0]
    if len(k) and len(q) > 60: D[k] = A[k] - np.median(A[q[::max(1, len(q) // 40)]], 0)
has = np.isfinite(D[:, 0, 0]); t = t[has]; D = D[has]; s = np.array([1.4826 * np.median(abs(d[::2, ::2] - np.median(d[::2, ::2]))) for d in D]); ok = s < 1.6 * np.median(s); print('frames used', ok.sum(), 'of', len(has), 'noise', round(float(np.median(s)), 2), flush=True)
D -= np.median(D[:, ::2, ::2], (1, 2), keepdims=True); star = 1.4826 * np.median(abs(D[ok][::3]), 0); D[:, star > 2.2 * np.median(star)] = np.nan         # leave out pixels under bright stars
obs = geom.observer(b); w = load.get_wcs(meta); tx, ty = [int(np.clip(h[k], 0, 2047)) // 256 * 256 + 128 for k in 'xy']; T = geom.Tile(w, tx, ty, t, obs, r['tref']); P = sign * T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]
g = np.arange(-R, R + 1); gx, gy = np.meshgrid(g, g); C = np.full((len(t), 2 * R + 1, 2 * R + 1), np.nan, 'f4')
for k in np.where(ok)[0]:
    c = [gy + P[k, 1] - y0, gx + P[k, 0] - x0]; m = np.isfinite(D[k]).astype('f4'); v = map_coordinates(np.nan_to_num(D[k]), c, order=1, cval=0); u = map_coordinates(m, c, order=1, cval=0); C[k] = np.where(u > .6, v / np.maximum(u, .6), np.nan)


def stack(m):
    q = C[m]; n = np.isfinite(q).sum(0); lo, hi = -5 * np.nanmedian(s), 5 * np.nanmedian(s); return np.where(n > 5, np.nanmean(np.clip(q, lo, hi), 0), np.nan), n


import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
v = np.where(ok & np.isfinite(C[:, R, R]))[0]; parts = [('all', v)] + [(f'part {i + 1}/4', p) for i, p in enumerate(np.array_split(v, 4))]; F, ax = plt.subplots(1, 7, figsize=(21, 3.4)); S0 = None
for a, (n, m) in zip(ax, parts):
    S, _ = stack(m); S -= np.nanmedian(S); S0 = S if S0 is None else S0; e = 1.4826 * np.nanmedian(abs(S)); a.imshow(S / e, origin='lower', extent=(-R - .5, R + .5) * 2, vmin=-3, vmax=8, cmap='gray'); a.set_title(f'{n}, {len(m)} frames, BTJD {t[m[0]]:.1f}-{t[m[-1]]:.1f}', fontsize=8)
prof = np.nanmean(S0[:, R - 1:R + 2], 1); ax[5].plot(g, prof); ax[5].set_title('along the columns (y), 3 px wide', fontsize=8); ax[5].axhline(0, lw=.5); ax[6].plot(g, np.nanmean(S0[R - 1:R + 2], 0)); ax[6].plot(g, np.nanmean(S0[R + 6:R + 13], 0)); ax[6].set_title('along rows: head (blue), 6 to 12 px above (orange)', fontsize=8); ax[6].axhline(0, lw=.5)
F.suptitle(f'{name} {mode} z {h["z"]:.1f} ({h["x"]:.1f}, {h["y"]:.1f}) sign {sign}: raw rows, running-median star subtraction, e/s'); F.tight_layout(); F.savefig(out, dpi=65)
e = 1.4826 * np.nanmedian(abs(S0 - np.nanmedian(S0))); print('pixel noise', round(float(e), 3), 'centre', round(float(S0[R, R]), 2), 'profile y -12..28:', [round(float(p), 2) for p in prof[R - 12:R + 29]]); print('box sums e/s: head 5x5', round(float(np.nansum(S0[R - 2:R + 3, R - 2:R + 3])), 1), ' tail y+3..+15, 7 wide', round(float(np.nansum(S0[R + 3:R + 16, R - 3:R + 4])), 1), ' y+16..+28', round(float(np.nansum(S0[R + 16:R + 29, R - 3:R + 4])), 1), ' below y-15..-3', round(float(np.nansum(S0[R - 15:R - 2, R - 3:R + 4])), 1), ' noise of a 13x7 box', round(float(e * 91 ** .5), 1))
