"""Session F: one small picture for p2. Top: DECam single exposures at the place of orbit G and the same sky on another night.
Bottom: ZTF difference images summed along the G path.  -> results/followup/s0007_1_4_784_1742_F.png"""
import json, pickle, numpy as np, pix3, fam3, t8, fit as F
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.time import Time
W = t8.W; f = pickle.load(open(W + 'fit_p2_G.pkl', 'rb')); H = 65
P = [(58882.24901, 'decam-929466-N23', 'r 30 s, 2020-02-03', 'r', '200203'), (58925.13812, 'decam-943708-N24', 'r 79 s, 2020-03-17', 'r', '200317'), (58828.35814, 'decam-916347-N14', 'z 266 s, 2019-12-11', 'z', '191211')]
pl = f.places(f.x[None], [F.ground_obs(m, 0, 0) for m, *_ in P])[0]
def stamp(ccd, ra, de, k=45):
    q = fam3.fmap(ccd); x, y = q['w'].all_world2pix(ra, de, 0); x, y = int(round(float(x))), int(round(float(y)))
    if not (k < x < q['sn'].shape[1] - k and k < y < q['sn'].shape[0] - k): return None
    return q['sn'][y - k:y + k + 1, x - k:x + k + 1]
def other(ra, de, night, want):
    best = None
    for c, n, fl in pix3.listing(ra, de) or []:
        if n[4:10] == night or n[4:8] == night[:4]: continue
        s = stamp(c, ra, de)
        if s is not None and (best is None or (fl == want) > (best[3] == want) or ((fl == want) == (best[3] == want) and fam3.fmap(c)['d5'] > best[2])): best = (s, n, fam3.fmap(c)['d5'], fl)
    return best
fig, ax = plt.subplots(2, 6, figsize=(15, 5.6)); ext = [-45 * .263, 45 * .263, -45 * .263, 45 * .263]
for j, ((m, c, lab, want, night), (ra, de)) in enumerate(zip(P, pl)):
    a = ax[0, 2 * j]; a.imshow(stamp(c, ra, de), origin='lower', cmap='gray_r', vmin=-2, vmax=8, extent=ext); a.set_title('DECam ' + lab + '\nat the place of orbit G', fontsize=8); a.plot([0], [0], marker='o', ms=16, mfc='none', mec='C3', mew=.8)
    o = other(ra, de, night, want); b = ax[0, 2 * j + 1]
    if o: b.imshow(o[0], origin='lower', cmap='gray_r', vmin=-2, vmax=8, extent=ext); b.set_title(f'same sky, {o[1][4:10]} {o[3]}\n(5 sigma depth {o[2]:.1f})', fontsize=8); b.plot([0], [0], marker='o', ms=16, mfc='none', mec='C3', mew=.8)
    for z in (a, b): z.tick_params(labelsize=6)
M = dict(np.load(W + 'ztf_p2_maps.npz')); a = ax[1, 0]; a.imshow(M['2019-20'][H - 30:H + 31, H - 30:H + 31], origin='lower', cmap='gray_r', vmin=-3, vmax=10, extent=[-30.5, 30.5, -30.5, 30.5]); a.set_title('ZTF 2019-20 on the path of G\n(G holds no ZTF image)', fontsize=8); a.tick_params(labelsize=6); j = 1
try:
    D = dict(np.load(W + 'ztf_p2c_cut.npz', allow_pickle=True)); K = sorted(k[2:] for k in D if k.startswith('m_')); seas = {}
    for k in K: y = Time(D['m_' + k][0] + 180, format='mjd').datetime.year; seas.setdefault(f'{y-1}-{str(y)[2:]}', []).append(k)
    for s_ in sorted(seas):
        ks = seas[s_]
        if len(ks) < 15 or j > 5: continue
        XI = np.round(np.array([D['x_' + k] for k in ks])).astype(int); A = np.array([D[k][0] for k in ks], 'f8'); B = np.array([D[k][1] for k in ks], 'f8'); n = np.arange(len(ks))[:, None]
        z = A[n, H + XI[:, :, 1], H + XI[:, :, 0]].sum(0) / np.sqrt(np.maximum(B[n, H + XI[:, :, 1], H + XI[:, :, 0]].sum(0), 1e-9)); kb = int(z.argmax()); a_ = np.zeros((61, 61)); b_ = np.zeros((61, 61))
        for i in range(len(ks)): y0, x0 = H + XI[i, kb, 1], H + XI[i, kb, 0]; a_ += A[i, y0 - 30:y0 + 31, x0 - 30:x0 + 31]; b_ += B[i, y0 - 30:y0 + 31, x0 - 30:x0 + 31]
        a = ax[1, j]; a.imshow(a_ / np.sqrt(np.maximum(b_, 1e-9)), origin='lower', cmap='gray_r', vmin=-3, vmax=10, extent=[-30.5, 30.5, -30.5, 30.5]); a.set_title(f'ZTF {s_}, {len(ks)} images\nbest of 300 orbits drawn from G', fontsize=8); a.tick_params(labelsize=6); j += 1
except Exception as e: print('no T6c cutouts', e)
for q in range(j, 6): ax[1, q].axis('off')
fig.suptitle('S7 cam 1 CCD 4 slow peak (784, 1742). Axes in arcsec. DECam stamps: CCD pixel directions. ZTF maps: east to the right, north up. Grey scale is S/N.', fontsize=9); fig.tight_layout(h_pad=2.5); fig.savefig('/home/user/wt-s7/results/followup/s0007_1_4_784_1742_F.png', dpi=75); print('saved')
