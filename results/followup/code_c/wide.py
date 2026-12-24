# if the TESS track were wrong by up to 30 (or 50) arcsec: anything star-like in the widened regions? (difference images)
from region import *; from scipy.ndimage import maximum_filter, distance_transform_edt as edt
for k in IM:
    c, H, L, h, xy, el = region(Time(IM[k][1]).mjd); z = np.load(f'../diff_{k}.npz'); D, E, N, ref = z['D'], z['E'], z['N'], z['ref']; p = 60; Hp = np.pad(H >= L[.99], p); d = edt(~Hp); g = np.arange(-h - p, h + p + 1)
    i, j = np.rint(N + h + p).astype(int), np.rint(E + h + p).astype(int); o = (i >= 0) & (j >= 0) & (i < d.shape[0]) & (j < d.shape[1]); W = np.where(o, d[np.clip(i, 0, d.shape[0] - 1), np.clip(j, 0, d.shape[1] - 1)], 999)
    q = np.nan_to_num(D); cor = q / np.hypot(1, .04 * maximum_filter(np.nan_to_num(ref), 7)); pk = (q == maximum_filter(q, 9)) & (cor >= 5)
    xx, yy = np.meshgrid(g, g); on = (xx > E.min() + 4) & (xx < E.max() - 4) & (yy > N.min() + 4) & (yy < N.max() - 4)
    for r in (30, 50): print(k, r, 'share of widened region on the chip %.3f' % (on & (d <= r)).sum().__truediv__((d <= r).sum()), [(round(float(E[a]), 0), round(float(N[a]), 0), round(float(cor[a]), 1), 'px', a[1], a[0]) for a in zip(*np.where(pk & (W <= r)))])
