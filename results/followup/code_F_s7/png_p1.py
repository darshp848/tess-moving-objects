"""Session F: one small picture for p1. Top: DECam single exposures at the place of orbit F2 and the same sky on another night.
Bottom: ZTF difference images summed along the F2 path (S/N maps, 1 arcsec grid).  -> results/followup/s0007_1_4_336_1813_F.png"""
import json, numpy as np, pix3, fam3, t8
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
W = t8.W; pr = {q['exposure']: q for q in json.load(open(W + 'pred_F2.json'))}
def stamp(ccd, ra, de, k=45):
    q = fam3.fmap(ccd); x, y = q['w'].all_world2pix(ra, de, 0); x, y = int(round(float(x))), int(round(float(y)))
    if not (k < x < q['sn'].shape[1] - k and k < y < q['sn'].shape[0] - k): return None
    return q['sn'][y - k:y + k + 1, x - k:x + k + 1]
def other(ra, de, night, want=None):
    best = None
    for c, n, f in pix3.listing(ra, de) or []:
        if n[4:10] == night or (want and f != want): continue
        s = stamp(c, ra, de)
        if s is not None and (best is None or fam3.fmap(c)['d5'] > best[2]): best = (s, n, fam3.fmap(c)['d5'], f)
    return best
P = [('c4d_191114_074456', 'decam-907568-N13', 'z 169 s, 2019-11-14', None), ('c4d_200131_040406', 'decam-928198-S18', 'g 30 s, 2020-01-31', 'g'), ('c4d_200203_055224', 'decam-929460-N9', 'g 30 s, 2020-02-03', 'g')]
fig, ax = plt.subplots(2, 6, figsize=(15, 5.4)); ext = [-45 * .263, 45 * .263, -45 * .263, 45 * .263]
for j, (e, c, lab, want) in enumerate(P):
    q = pr[e]; pix3.listing(q['ra'], q['dec']); s = stamp(c, q['ra'], q['dec']); a = ax[0, 2 * j]; a.imshow(s, origin='lower', cmap='gray_r', vmin=-2, vmax=8, extent=ext); a.set_title('DECam ' + lab + '\nat the F2 place', fontsize=8); a.plot([0], [0], marker='o', ms=16, mfc='none', mec='C3', mew=.8)
    o = other(q['ra'], q['dec'], e[4:10], want) or other(q['ra'], q['dec'], e[4:10]); b = ax[0, 2 * j + 1]
    if o: b.imshow(o[0], origin='lower', cmap='gray_r', vmin=-2, vmax=8, extent=ext); b.set_title(f'same sky, {o[1][4:10]} {o[3]}\n(5 sigma depth {o[2]:.1f})', fontsize=8); b.plot([0], [0], marker='o', ms=16, mfc='none', mec='C3', mew=.8)
    for z in (a, b): z.tick_params(labelsize=6)
M = dict(np.load(W + 'ztf_p1_maps.npz')); k = 0; H = 65
a = ax[1, 0]; a.imshow(M['2019-20'][H - 30:H + 31, H - 30:H + 31], origin='lower', cmap='gray_r', vmin=-3, vmax=10, extent=[-30.5, 30.5, -30.5, 30.5]); a.set_title('ZTF 2019-20 on the F2 path\n(orbit holds no ZTF image)', fontsize=8); a.tick_params(labelsize=6)
from astropy.time import Time
D = dict(np.load(W + 'ztf_p1c_cut.npz', allow_pickle=True)); K = sorted(k[2:] for k in D if k.startswith('m_')); seas = {}
for k in K: y = Time(D['m_' + k][0] + 180, format='mjd').datetime.year; seas.setdefault(f'{y-1}-{str(y)[2:]}', []).append(k)
j = 1
for s_ in sorted(seas):
    ks = seas[s_]
    if len(ks) < 15 or j > 5: continue
    XI = np.round(np.array([D['x_' + k] for k in ks])).astype(int); A = np.array([D[k][0] for k in ks], 'f8'); B = np.array([D[k][1] for k in ks], 'f8'); n = np.arange(len(ks))[:, None]
    z = A[n, H + XI[:, :, 1], H + XI[:, :, 0]].sum(0) / np.sqrt(np.maximum(B[n, H + XI[:, :, 1], H + XI[:, :, 0]].sum(0), 1e-9)); kb = int(z.argmax()); a_ = np.zeros((61, 61)); b_ = np.zeros((61, 61))
    for i in range(len(ks)): y0, x0 = H + XI[i, kb, 1], H + XI[i, kb, 0]; a_ += A[i, y0 - 30:y0 + 31, x0 - 30:x0 + 31]; b_ += B[i, y0 - 30:y0 + 31, x0 - 30:x0 + 31]
    a = ax[1, j]; a.imshow(a_ / np.sqrt(np.maximum(b_, 1e-9)), origin='lower', cmap='gray_r', vmin=-3, vmax=10, extent=[-30.5, 30.5, -30.5, 30.5]); a.set_title(f'ZTF {s_}, {len(ks)} images\nbest of 300 orbits drawn from F2', fontsize=8); a.tick_params(labelsize=6); j += 1
for q in range(j, 6): ax[1, q].axis('off')
fig.suptitle('S7 cam 1 CCD 4 slow peak (336, 1813). Axes in arcsec. DECam stamps: CCD pixel directions. ZTF maps: east to the right, north up. Grey scale is S/N.', fontsize=9); fig.tight_layout(h_pad=2.5); fig.savefig('/home/user/wt-s7/results/followup/s0007_1_4_336_1813_F.png', dpi=75); print('saved')
