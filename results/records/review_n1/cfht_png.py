"""Reviewer: stamps (north up after the affine tie is not applied; raw chip pixels) at the claimed place, both nights.
Rows: sky place of 13 Dec, sky place of 14 Dec. cfht_png.py CAT.pkl band OUT.png"""
import sys, pickle, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from cfht_obj import P, CL, RATE, tan, pix
band = sys.argv[2]; ids = sorted(k for k, v in P.items() if v['band'] == band); H = 40
fig, ax = plt.subplots(2, len(ids), figsize=(1.6 * len(ids), 3.6))
for r, night in enumerate((13, 14)):
    ra, de, t0 = CL[night]; p0 = np.array(tan(ra, de))
    for j, k in enumerate(ids):
        fr = P[k]; same = int(fr['mjd']) == 55165 + night; pred = p0 + RATE * (fr['mjd'] - t0) if same else p0; a = ax[r, j]; a.set_xticks([]); a.set_yticks([])
        for e in fr['E']:
            x, y = pix(e, pred); ny, nx = e['img'].shape
            if H < x < nx - H and H < y < ny - H:
                s = e['img'][int(y) - H:int(y) + H + 1, int(x) - H:int(x) + H + 1] / e['rms']; a.imshow(s, origin='lower', vmin=-3, vmax=10, cmap='gray_r'); a.plot([H + x - int(x)], [H + y - int(y)], 'o', mfc='none', mec='r', ms=14, mew=.6)
                if len(sys.argv) > 4 and night == 13 and same: np.set_printoptions(linewidth=250); print(k, e['ext'], 'x,y %.1f %.1f' % (x, y)); print(np.round(s[H - 7:H + 8, H - 7:H + 8]).astype(int))
                break
        a.set_title(('%s\n%d Dec %s' % (k, int(fr['mjd']) - 55165, 'moving' if same else 'fixed')), fontsize=6)
    ax[r, 0].set_ylabel('place of %d Dec' % night, fontsize=7)
fig.suptitle('CFHT MegaCam %s, 15 arcsec stamps, grey scale -3 to 10 sigma (reviewer)' % band, fontsize=8); fig.tight_layout(); fig.savefig(sys.argv[3], dpi=110)
