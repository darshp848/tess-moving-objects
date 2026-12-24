# controls for the pair, other star-like changes in the whole cutouts, and the picture
import sys; from look import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
res = {}
for k in IM:
    C = json.load(open(f'../cand_{k}.json')); w = C['star_width']; T = [q for q in C['cands'] if q['tr']]; S = [q for q in T if abs(q['width'] / w - 1) <= .25]; res[k] = S
    print(k, 'star width %.2f' % w, 'absent on other nights', len(T), 'star-like', len(S), [(round(q['E']), round(q['N']), round(q['sn'], 1), round(q['width'], 2), round(q['ra'], 5), round(q['dec'], 5)) for q in S], 'in 95%', sum(q['in95'] for q in S))
rng = np.random.default_rng(2); reg = {k: region(Time(t).mjd) for k, (c, t) in IM.items()}; both = one = 0; cnt = dict.fromkeys(IM, 0)
def ins(k, e, n, o): c, H, L, h, *_ = reg[k]; i, j = int(round(n - o[1])) + h, int(round(e - o[0])) + h; return 0 <= i < H.shape[0] and 0 <= j < H.shape[1] and H[i, j] >= L[.95]
for _ in range(50):
    r, a = rng.uniform(60, 110), rng.uniform(0, 2 * np.pi); o = (r * np.cos(a), r * np.sin(a)); p = {k: any(ins(k, q['E'], q['N'], o) for q in res[k]) for k in IM}
    for k in IM: cnt[k] += p[k]
    both += all(p.values())
print('50 shifted tracks (60 to 110 arcsec): pass A, B', cnt, 'both', both)
f, ax = plt.subplots(2, 2, figsize=(13, 9.5))
for r, k in enumerate(IM):
    z = np.load(f'../diff_{k}.npz'); E, N = z['E'], z['N']; c, H, L, h, xy, el = reg[k]
    for q, (d, ti) in enumerate(((z['T'], 'image'), (z['D'], 'image minus median of other nights'))):
        a = ax[r, q]; m = a.pcolormesh(E[::2, ::2], N[::2, ::2], d[::2, ::2], cmap='gray_r', vmin=-4, vmax=10, shading='nearest', rasterized=True); g = np.arange(-h, h + 1); a.contour(g, g, H, levels=[L[.99], L[.95]], colors=['tab:orange', 'tab:blue'], linewidths=1.2)
        x = (max(-h, E.min()), min(h, E.max())); a.set_xlim(x[1], x[0]); y = 60 if r == 0 else 80; a.set_ylim(-y, y); a.set_aspect('equal'); a.set_title(f'{IM[k][1]} UTC, DECam z: {ti}', fontsize=10); a.set_xlabel('arcsec east of the median place'); a.set_ylabel('arcsec north')
    f.colorbar(m, ax=ax[r], label='S/N', shrink=.8)
f.text(.5, .01, 'Blue: region that holds 95% of the allowed orbits. Orange: 99%. An object of z 22 would show as a black dot of S/N about 9 (top) or 7 (bottom).', ha='center', fontsize=10)
f.savefig('/home/user/tess-moving-objects/results/followup/s0003_315_432_decam.png', dpi=85, bbox_inches='tight')
