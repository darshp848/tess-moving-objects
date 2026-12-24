"""Reviewer: one small picture per object from the saved stamps: detection image (left) and other-night images of the same sky place."""
import sys, json, glob, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
D = '/root/work/g_rev/stamps/'; R = json.load(open(D + 'pix.json')); H = 24
def show(a, f, title, col):
    d = dict(np.load(f, allow_pickle=True)); s = d['s']; x, y = float(d['x']), float(d['y']); xi, yi = int(round(x)), int(round(y)); c = s[max(0, yi - H):yi + H + 1, max(0, xi - H):xi + H + 1]
    m = np.nanmedian(c); sd = 1.4826 * np.nanmedian(abs(c - m)); a.imshow(gaussian_filter(np.nan_to_num(c, nan=m), 0.7), vmin=m - 2 * sd, vmax=m + 8 * sd, cmap='gray', origin='lower')
    a.plot(x - max(0, xi - H), y - max(0, yi - H), 'o', mfc='none', mec=col, ms=14, mew=0.8); a.set_title(title, fontsize=6, color=col, pad=2); a.set_xticks([]); a.set_yticks([])
for o in ('p1', 'p2'):
    rows = [(k.split()[1], v) for k, v in R.items() if k.startswith(o)]
    if o == 'p1' and os.path.exists(D + 'fwd.json'):
        F = json.load(open(D + 'fwd.json'))
        for e in ('c4d_230617_064551', 'c4d_240627_082155'):
            if e in F: rows.append((e, dict(band=F[e]['band'], sn_map=F[e]['sn'], width_ratio=F[e]['width_ratio'], fwd=True, others=[dict(image=x[0], band=x[1], sn_max_06=x[2]) for x in F[e]['others']])))
    f, ax = plt.subplots(len(rows), 5, figsize=(6.2, 1.3 * len(rows)), squeeze=False)
    for i, (im, v) in enumerate(rows):
        pre = D + ('fwd_' + im if v.get('fwd') else o + '_' + im + '_self'); show(ax[i, 0], pre + '.npz', '%s %s  S/N %.1f  width %.2f' % (im[4:], v['band'], v['sn_map'], v['width_ratio']), 'r')
        for j in range(1, 5):
            if j - 1 < len(v['others']):
                w = v['others'][j - 1]; fn = D + ('fwd_' + im + '_oth_' if v.get('fwd') else o + '_' + im + '_oth_') + w['image'] + '.npz'
                if os.path.exists(fn): show(ax[i, j], fn, '%s %s  S/N %.1f' % (w['image'][4:10], w['band'], w['sn_max_06']), 'c'); continue
            ax[i, j].axis('off')
    f.suptitle('%s: detection image (red) and the same sky place on other nights (blue); 12.6 arcsec across; reviewer' % o, fontsize=6.5); f.tight_layout(rect=(0, 0, 1, 0.975), pad=0.3)
    out = sys.argv[1] + '/s0013_1_3_%s_review_G.png' % ('869_1928' if o == 'p1' else '995_1995'); f.savefig(out, dpi=92); print(out, os.path.getsize(out))
