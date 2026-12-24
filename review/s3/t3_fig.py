"""Picture for test 3: smoothed S/N maps at the reported place on the night of the claim and on another night."""
import sys; sys.path.insert(0, '/home/user/tess-moving-objects/review/s3'); import t3_pixels as T, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
rows = [('27 Dec 2015 z', 'decam-506004-N18', 17.912608, -9.349292, 'decam-768057-N21', '2 Sep 2018 z'), ('18 Sep 2017 r', 'decam-678984-S15', 23.835792, -7.187553, 'decam-697271-S31', '18 Nov 2017 r (chip edge)'),
        ('30 Oct 2017 i', 'decam-692416-N31', 22.835894, -7.595677, 'decam-505998-S1', '27 Dec 2015 z'), ('19 Oct 2018 z', 'decam-785020-N14', 25.215138, -6.550192, 'decam-698772-S22', '23 Nov 2017 z'),
        ('30 Nov 2018 r', 'decam-797876-S16', 24.264752, -6.738673, 'decam-678984-S30', '18 Sep 2017 r')]
fig, ax = plt.subplots(2, 5, figsize=(12.5, 5.6)); h = 30
for j, (lab, c, ra, de, o, olab) in enumerate(rows):
    for i, (name, l) in enumerate(((c, lab), (o, 'same place, ' + olab))):
        B = T.box(name, ra, de, 60); x, y = int(round(B['px'])), int(round(B['py'])); s = np.full((2 * h + 1, 2 * h + 1), np.nan); sn = B['sn']
        for yy in range(-h, h + 1):
            for xx in range(-h, h + 1):
                if 0 <= y + yy < sn.shape[0] and 0 <= x + xx < sn.shape[1]: s[yy + h, xx + h] = sn[y + yy, x + xx]
        ax[i, j].imshow(s, origin='lower', cmap='gray', vmin=-3, vmax=10); ax[i, j].add_patch(plt.Circle((h, h), 6, fill=False, color='tab:orange', lw=1)); ax[i, j].set_title(l, fontsize=8); ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
fig.suptitle('Review R: smoothed S/N maps, 16 arcsec boxes (CCD orientation). Circle: place reported by worker C.\nTop: night of the claim. Bottom: another night, same sky place.', fontsize=9)
fig.tight_layout(); fig.savefig('/home/user/tess-moving-objects/review/s3/t3_cutouts.png', dpi=75)
