"""Picture: every night, the image centred on the place of the final orbit (left) and the same sky place on another night (right). 12 arcsec wide, north up, east left."""
import sys, json, glob, numpy as np, orb, srch, pa, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import map_coordinates, gaussian_filter
D = '/home/user/pairA_data/'; Z = np.load(sys.argv[1]); X, V = Z['X'][:1], Z['V'][:1]; KEYS = sys.argv[3:]; n = len(KEYS); nc = 5; nr = -(-n // nc); fig, ax = plt.subplots(nr, 2 * nc, figsize=(2 * nc * 1.25, nr * 1.85), squeeze=False)
for a in ax.ravel(): a.axis('off')
g = np.linspace(-6, 6, 61); E, N = np.meshgrid(g, g); O = []
def cutout(x, ra, dec):
    c = srch.Cut(x['lay'], x['id'], round(ra, 4), round(dec, 4), 30., False)
    if not c.ok: return None
    u, v = c.pix(ra + E / 3600 / np.cos(np.radians(dec)), dec + N / 3600); s = map_coordinates(gaussian_filter(np.where(c.bad, 0, c.a - c.bg), .8), [v, u], order=1, cval=np.nan); return s / (np.median(c.sd) / 2.8)
for k, key in enumerate(KEYS):
    t = [v for v in pa.TG.values() if v['key'] == key][0]; r, d, _ = orb.seen(X, V, *orb.ctio(t['jd'])); ra, dec = float(r[0, 0]), float(d[0, 0]); S = json.load(open(D + f'lists/set_{key}.json')); me = [x for x in S if x['key'] == key][0]; ot = [x for x in S if pa.night(x['mjd']) != pa.night(me['mjd']) and x['filt'] == me['filt'] and x['key'][4:10] != '171010'] or [x for x in S if pa.night(x['mjd']) != pa.night(me['mjd']) and x['filt'] in 'gri']
    A = cutout(me, ra, dec); B = None
    for x in ot[:4]:
        B = cutout(x, ra, dec)
        if B is not None and np.isfinite(B).mean() > .95: break
    for j, (im_, lab) in enumerate(((A, f'20{key[4:6]}-{key[6:8]}-{key[8:10]} {me["filt"]}'), (B, f'20{x["key"][4:6]}-{x["key"][6:8]}-{x["key"][8:10]} {x["filt"]}'))):
        a = ax[k // nc, 2 * (k % nc) + j]
        if im_ is None: continue
        a.imshow(im_, origin='lower', cmap='gray_r', vmin=-3, vmax=10, extent=(-6, 6, -6, 6)); a.set_xlim(6, -6); a.set_title(lab, fontsize=7, color='k' if j == 0 else '#666'); a.plot([0, 0], [2, 3.2], '-', color='#d1495b', lw=1); a.plot([2, 3.2], [0, 0], '-', color='#d1495b', lw=1)
fig.suptitle('Pair A: place of the final orbit in DECam images (left of each pair) and the same sky on another night (right). 12" wide, north up, east left', fontsize=8); fig.tight_layout(rect=(0, 0, 1, .95), h_pad=1.6); fig.savefig(sys.argv[2], dpi=130)
