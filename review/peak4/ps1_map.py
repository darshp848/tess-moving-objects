"""Pan-STARRS stack map around the exact frozen orbit (rigid offsets +-8"), peak 4 and the known object; picture."""
import json, os, numpy as np, ps1
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
g = np.arange(-8, 8.01, .25); GE, GN = np.meshgrid(g, g); R = np.hypot(GE, GN); fig, ax = plt.subplots(1, 4, figsize=(13, 3.6)); out = {}
for col, target in ((0, 'peak4'), (2, 'known')):
    Pl = json.load(open(ps1.W + f'ps1_places_{target}.json')); a = np.zeros(GE.shape); b = a.copy(); a5 = a.copy(); b5 = a.copy(); n = 0
    for x, ra, de in zip(Pl['L'], Pl['ra'], Pl['de']):
        f = ps1.P + f"{target}_{x['file'].split('/')[-1]}.npz"
        if not os.path.exists(f): continue
        z = dict(np.load(f))
        if 'fail' in z or not .5 <= float(z['n']) <= 2.: continue
        c = np.cos(np.radians(de)); p, q = ps1.read(z, ra + GE / 3600 / c, de + GN / 3600, x['filt']); a += p; b += q; s = p / np.sqrt(np.maximum(q, 1e-12)); k = abs(s) <= 5; a5 += p * k; b5 += q * k; n += q[32, 32] > 0
    for j, (A, B, lab) in enumerate(((a, b, 'all reads'), (a5, b5, 'single reads beyond 5 sigma left out (post hoc)'))):
        S = A / np.sqrt(np.maximum(B, 1e-9)); m = np.unravel_index(np.where(R <= 6, S, -99).argmax(), S.shape); out[f'{target} {lab}'] = dict(warps=int(n), sn_exact=float(S[32, 32]), max=float(S[m]), max_E=float(GE[m]), max_N=float(GN[m]), outside_3arcsec_mean=float(S[R > 3].mean()), outside_3arcsec_sd=float(S[R > 3].std()), outside_3arcsec_max=float(S[R > 3].max()))
        ax[col + j].imshow(S[:, ::-1], origin='lower', extent=(8, -8, -8, 8), cmap='gray', vmin=-3, vmax=max(6, .7 * S[32, 32])); ax[col + j].set_title(f"{target}: {int(n)} warps, S/N {S[32, 32]:.1f}\n{lab}", fontsize=7); ax[col + j].tick_params(labelsize=6)
        print(target, lab, out[f'{target} {lab}'])
fig.suptitle('Pan-STARRS1 warps 2009-2014 minus stack, summed at predicted places (peak 4: frozen ZTF orbit; known: JPL). Arcsec, east left', fontsize=8); fig.tight_layout(); fig.savefig('maps_ps1.png', dpi=70); json.dump(out, open('t7_ps1_maps.json', 'w'), indent=1)
