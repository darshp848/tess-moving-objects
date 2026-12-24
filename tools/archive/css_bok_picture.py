"""Picture of peak 3 in the single Bok images of 2025-03-23, and the same sky on other Bok nights. Smoothed with the star shape (each pixel = light of a star at that place / its error)."""
import json, numpy as np, css, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from astropy.time import Time
R = '../../results/archive/'; V = sorted([v for v in json.load(open(R + 'peak3_catch.json'))['images'] if v['source'] == 'catalina_bokneosurvey'], key=lambda v: v['jd_mid']); A = [v for v in V if '20250323' in v['product']]; r0, d0 = np.mean([v['ra'] for v in A]), np.mean([v['dec'] for v in A])
M = [m for m in css.loadall(A, r0, d0) if m.ok]; C = [c for c in css.listing(r0, d0, '2019-11-20', '2026-11-01', 'catalina_bokneosurvey') if abs(c['jd_mid'] - A[0]['jd_mid']) > .6]; O = [m for m in css.loadall(C[:16], r0, d0) if m.ok]
g = np.arange(-14, 14.01, .3); E, N = np.meshgrid(g, g); q = css.off(r0, d0, E.ravel(), N.ravel()); sn = lambda m: (lambda x: (x[0] / x[1]).reshape(E.shape))(m.flux(*q)); fig, ax = plt.subplots(1, 6, figsize=(15, 2.9)); P = {round(v['jd_mid'], 6): (v['ra'], v['dec']) for v in A}
def comb(I): F = np.array([m.flux(*q) for m in I]); w = np.where(np.isfinite(F[:, 0]), 1 / F[:, 1] ** 2, 0); return (np.nansum(np.nan_to_num(F[:, 0]) * w, 0) / np.sqrt(w.sum(0))).reshape(E.shape)
def show(a, Z, t, c=None):
    a.imshow(Z, origin='lower', extent=[g[0], g[-1], g[0], g[-1]], cmap='gray_r', vmin=-3, vmax=12); a.invert_xaxis(); a.set_title(t, fontsize=8); a.tick_params(labelsize=6)
    for x, y, k in c or []: a.add_patch(plt.Circle((x, y), 1.8, fill=False, color=k, lw=1))
pl = [((P[round(m.jd, 6)][0] - r0) * np.cos(np.radians(d0)) * 3600, (P[round(m.jd, 6)][1] - d0) * 3600) for m in M]
for a, m, p in zip(ax, M, pl): show(a, sn(m), Time(m.jd, format='jd').iso[:19], [(*p, 'tab:red')])
show(ax[4], comb(M), 'four images, sky fixed', [(*p, 'tab:red') for p in pl]); show(ax[5], comb(O), f'{len(O)} images of other nights:\n' + ', '.join(sorted({Time(m.jd, format="jd").iso[:10] for m in O})), [(*p, 'tab:red') for p in pl])
ax[0].set_ylabel('north, arcsec', fontsize=7); fig.text(.5, .01, 'Peak 3, Bok 2.3 m, 30 s per image, no filter. Red: place predicted from the orbit without these images. East left. Grey scale: S/N -3 to 12.', ha='center', fontsize=8); fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(R + 'peak3_bok_2025-03-23.png', dpi=110); print(len(M), len(O))
