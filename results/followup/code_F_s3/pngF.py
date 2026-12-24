"""Picture: DECam single exposures at the source and ZTF stacks along the orbit."""
import sys, json, glob, numpy as np
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O, dF, zF
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = {r['image']: r for r in json.load(open(O.W / 'tgt_decam_A.json'))}; fig, ax = plt.subplots(2, 4, figsize=(11, 5.8)); k = 0
for im, lab in (('c4d_151227_023318', '27 Dec 2015 z'), ('c4d_171030_045329', '30 Oct 2017 i'), ('c4d_171030_045528', '30 Oct 2017 z')):
    r = R[im]; s = (r['pass'] or r['in_ellipse_all'])[0]; c = dF.cut(r['ccd'], 'ls-dr10', r['pred'][0], r['pred'][1], r['half_px']); d = np.hypot((c['ra'] - s['ra']) * np.cos(np.radians(s['dec'])), c['dec'] - s['dec']); a, b = np.unravel_index(d.argmin(), d.shape); h = 28
    ax[0, k].imshow(c['im'][a - h:a + h + 1, b - h:b + h + 1], origin='lower', cmap='gray', vmin=-2 * c['sd'] * 3, vmax=8 * c['sd'] * 3); ax[0, k].set_title(f"DECam {lab}\nS/N {s['sn']}, {h * 2 * .263:.0f} arcsec wide", fontsize=9); ax[0, k].axis('off'); k += 1
# the same sky place of 30 Oct 2017 in another night (deepest same-band image used in the test)
r = R['c4d_171030_045528']; s = r['in_ellipse_all'][0]; f = sorted(glob.glob(str(dF.CC / f"cut_ls-dr10_*_{r['pred'][0]:.5f}_{r['pred'][1]:.5f}_{r['half_px'] + 12}.npz")))
if f:
    c = dict(np.load(f[0])); d = np.hypot((c['ra'] - s['ra']) * np.cos(np.radians(s['dec'])), c['dec'] - s['dec']); a, b = np.unravel_index(d.argmin(), d.shape); h = 28
    ax[0, 3].imshow(c['im'][a - h:a + h + 1, b - h:b + h + 1], origin='lower', cmap='gray', vmin=-2 * c['sd'] * 3, vmax=8 * c['sd'] * 3); ax[0, 3].set_title('same sky place as 30 Oct 2017,\nanother night', fontsize=9)
ax[0, 3].axis('off')
tag, RR, t, fam, psi, phi, nl = zF.load('B'); T = json.load(open(O.W / 'ztf_test_B.json')); g = np.arange(-15, 15.01, .5); ox, oy = [v.ravel() for v in np.meshgrid(g, g)]
for j, (nm, key, m) in enumerate((('before MJD 59400', 'first', t < zF.SPLIT), ('from MJD 59400 (predicted)', 'second_B2', t >= zF.SPLIT))):
    P, F_ = zF.cap(psi[m], phi[m]); a0 = T[key]['alpha']; A, B = zF.sums(P, F_, a0 * fam[m][None, :, 0], a0 * fam[m][None, :, 1], ox, oy); z = (A / np.sqrt(np.maximum(B, 1e-9))).reshape(len(g), len(g))
    q = ax[1, j].imshow(z, origin='lower', extent=[-15, 15, -15, 15], cmap='viridis', vmin=-4, vmax=max(8, z.max())); ax[1, j].set_title(f"ZTF, {int(m.sum())} images {nm}\nS/N {T[key]['sn']} on the orbit", fontsize=9); ax[1, j].set_xlabel('arcsec east of the orbit'); plt.colorbar(q, ax=ax[1, j], fraction=.046)
ax[1, 0].set_ylabel('arcsec north')
al = np.arange(-3, 3.001, .05); z1 = []; z2 = []
for m, zz in ((t < zF.SPLIT, z1), (t >= zF.SPLIT, z2)):
    P, F_ = zF.cap(psi[m], phi[m]); A, B = zF.sums(P, F_, al[:, None] * fam[m][None, :, 0], al[:, None] * fam[m][None, :, 1], np.zeros(1), np.zeros(1)); zz.append(A[:, 0] / np.sqrt(np.maximum(B[:, 0], 1e-9)))
ax[1, 2].plot(al, z1[0], label='before MJD 59400'); ax[1, 2].plot(al, z2[0], label='from MJD 59400'); ax[1, 2].set_xlabel('family member (sigma of Fit B)'); ax[1, 2].set_ylabel('summed S/N'); ax[1, 2].legend(fontsize=7); ax[1, 2].set_title('ZTF S/N along the DECam orbit family', fontsize=9)
S = T.get('first_by_season', {}); S2 = T.get('second_by_season', {}); yy = list(S) + list(S2); vv = [S[k][0] for k in S] + [S2[k][0] for k in S2]; ax[1, 3].bar(yy, vv, color=['C0'] * len(S) + ['C1'] * len(S2)); ax[1, 3].set_title('ZTF S/N by season', fontsize=9); ax[1, 3].tick_params(axis='x', labelsize=7)
fig.suptitle('S3 1-3 slow (373.7, 1776.3) = 2026 XB1 = GCT0204: ground images on the orbit from TESS + DECam 2015 to 2018', fontsize=10); plt.tight_layout(); fig.savefig('/home/user/wt-s3/results/followup/s0003_1_3_374_1776_F.png', dpi=80)
