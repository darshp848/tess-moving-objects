"""Picture: S/N stamps (41 px) at the predicted place. Row 1: the seven images. Row 2: other nights at the two blended places."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, json
W = '/home/user/work/fu_review2/data/'; M = json.load(open('/home/user/work/fu_review2/measured.json'))
top = [n for n in M if 'ra' in M[n]]
bot = [('ksb_160216_055141', 'ksb_160216_055141'), ('ksb_160216_055141', 'ksb_160313_052110'), ('ksb_160216_055141', 'ksb_160402_044927'), ('ksb_160216_055141', 'ksb_170227_080225'),
       ('k4m_160225_070537', 'k4m_160225_070537'), ('k4m_160225_070537', 'k4m_160429_032324'), ('k4m_160225_070537', 'ksb_160402_044927')]
fig, ax = plt.subplots(2, 7, figsize=(14, 4.6))
for a, n in zip(ax[0], top):
    a.imshow(np.load(W + f'stamp_{n}.npy'), origin='lower', vmin=-3, vmax=10, cmap='gray'); a.set_title(f"{n}\n{M[n]['file'].split('_')[-1][:-5]} S/N {M[n]['sn_1arcsec']:.1f}", fontsize=7)
for a, (p, k) in zip(ax[1], bot):
    a.imshow(np.load(W + f'stamp_{p}__{k}.npy'), origin='lower', vmin=-3, vmax=10, cmap='gray'); a.set_title(f'place of {p[4:10]}\nin {k}', fontsize=7)
for a in ax.ravel():
    a.plot([20], [20], 'o', mfc='none', mec='r', ms=14, mew=.6); a.set_xticks([]); a.set_yticks([])
fig.suptitle('Reviewer stamps, S/N scale -3 to 10, circle = place predicted from the claim state vector (detector orientation)', fontsize=8); fig.tight_layout()
fig.savefig('/home/user/tess-moving-objects/results/followup/code_c/review_S21/review_stamps.png', dpi=70)
