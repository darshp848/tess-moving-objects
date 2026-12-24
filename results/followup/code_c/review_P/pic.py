"""Stamps (16 arcsec) at the reviewer's expected places, 20 images."""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
W = '/home/user/work/fu_review/'; M = [m for m in json.load(open(W + 'meas.json')) if 'ra' in m]
fig, ax = plt.subplots(4, 5, figsize=(10, 8.4))
for a, m in zip(ax.ravel(), M):
    try: s = np.load(W + 'stamp_' + m['chip'] + '.npy')
    except FileNotFoundError: a.set_title(m['image'][4:] + ' no stamp', fontsize=7); a.axis('off'); continue
    v = s[np.isfinite(s)]; md = np.median(v); sd = 1.4826 * np.median(np.abs(v - md))
    a.imshow(s, origin='lower', cmap='gray_r', vmin=md - 2 * sd, vmax=md + 8 * sd); a.set_xticks([]); a.set_yticks([])
    a.plot([30, 30], [36, 42], 'r-', lw=0.8); a.plot([36, 42], [30, 30], 'r-', lw=0.8)
    a.set_title('%s %s S/N %.0f' % (m['image'][4:], m['band'], m['peak_sn']), fontsize=7)
fig.suptitle('Reviewer stamps, 61 px (16 arcsec), detector orientation; red ticks mark the predicted place', fontsize=9)
fig.tight_layout(); fig.savefig('/home/user/tess-moving-objects/results/followup/code_c/review_P/review_stamps.png', dpi=70)
