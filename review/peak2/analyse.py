"""Tests 1 to 3 from an extraction file (extract.py). usage: analyse.py extraction_name label [expected r mag]"""
import numpy as np, json, sys, lib
from scipy.optimize import least_squares
name, lab = sys.argv[1:3]; RM = float(sys.argv[3]) if len(sys.argv) > 3 else 22.33
Z = np.load(lib.W + name + '.npz'); M, Cc, Sc = Z['map'], Z['ctl'], Z['scr']; t = Z['t']; filt = Z['filt']; AC = Z['AC']; n = len(t)
F = 10 ** (-.4 * (RM - 25)); g = np.arange(-10, 10.01, .25); GE, GN = np.meshgrid(g, g); R = np.hypot(GE, GN)
p = np.arange(-1.5, 1.51, .5); PR = np.hypot(*np.meshgrid(p, p)) <= 1.5
def stat(m):
    """All statistics for the images in mask m."""
    a, b = M[m, 0].sum(0), M[m, 1].sum(0); S = a / np.sqrt(np.maximum(b, 1e-9)); A = S[40, 40]; B = S[R <= 1.5].max()
    j = np.unravel_index(np.where(R <= 10, S, -9).argmax(), S.shape)
    ca, cb = Cc[m, 0].sum(0), Cc[m, 1].sum(0); ok = cb[:, 3, 3] > .5 * b[40, 40]; CS = ca / np.sqrt(np.maximum(cb, 1e-9)); cA = CS[ok, 3, 3]; cB = CS[ok][:, PR].max(1)
    sa, sb = Sc[m, 0].sum(0), Sc[m, 1].sum(0); ok2 = sb > .5 * b[40, 40]; sA = (sa / np.sqrt(np.maximum(sb, 1e-9)))[ok2]
    r = dict(images=int(m.sum()), expected=float(F * np.sqrt(b[40, 40])), A_exact=float(A), B_within_1p5=float(B), max_in_10arcsec=float(S[j]), max_at_E=float(GE[j]), max_at_N=float(GN[j]),
             mag_r=float(25 - 2.5 * np.log10(max(a[40, 40] / b[40, 40], 1e-9))),
             rigid=dict(n=int(ok.sum()), A_mean=float(cA.mean()), A_sd=float(cA.std()), A_max=float(cA.max()), n_ge_A=int((cA >= A).sum()), B_median=float(np.median(cB)), B_max=float(cB.max()), n_ge_B=int((cB >= B).sum())),
             scrambled=dict(n=int(ok2.sum()), mean=float(sA.mean()), sd=float(sA.std()), max=float(sA.max()), n_ge_A=int((sA >= A).sum())))
    r['A_in_control_sd'] = float((A - cA.mean()) / cA.std()); return r, S
def show(k, r):
    print('%-22s n %4d expected %5.1f | A %6.2f (%5.1f sd)  B %6.2f | max %5.2f at E %+5.2f N %+5.2f | rigid ctl: n %d mean %+.2f sd %.2f max %.2f, >=A: %d; B max %.2f | scrambled: mean %+.2f sd %.2f max %.2f, >=A: %d | r %.2f' % (
        k, r['images'], r['expected'], r['A_exact'], r['A_in_control_sd'], r['B_within_1p5'], r['max_in_10arcsec'], r['max_at_E'], r['max_at_N'], r['rigid']['n'], r['rigid']['A_mean'], r['rigid']['A_sd'], r['rigid']['A_max'], r['rigid']['n_ge_A'], r['rigid']['B_max'], r['scrambled']['mean'], r['scrambled']['sd'], r['scrambled']['max'], r['scrambled']['n_ge_A'], r['mag_r']), flush=True)
out = {}; maps = {}; allm = np.ones(n, bool)
seas = np.floor((t - 2451545 - 182) / 365.25).astype(int) + 2000          # season label = year in which it starts (July to June)
sets = [('all', allm), ('g', filt == 'zg'), ('r', filt == 'zr'), ('odd', np.arange(n) % 2 == 1), ('even', np.arange(n) % 2 == 0)] + [('season %d-%02d' % (s, (s + 1) % 100), seas == s) for s in np.unique(seas)]
for k, m in sets:
    if m.sum() < 3: continue
    out[k], maps[k] = stat(m); show(k, out[k])
# ---- test 2a: who carries the sum
psi0, phi0 = M[:, 0, 40, 40], M[:, 1, 40, 40]; fl = psi0.sum() / phi0.sum(); con = psi0 ** 2 / np.maximum(phi0, 1e-12) * np.sign(psi0); o = np.argsort(-con); k5 = max(1, int(round(.05 * n)))
m = allm.copy(); m[o[:k5]] = False; r, _ = stat(m); out['without top 5%'] = r; r['expected_from_full_flux'] = float(fl * np.sqrt(phi0[m].sum())); show('without top 5%% (%d)' % k5, r); print('   expected for the remaining weight at the full-stack flux: %.2f' % r['expected_from_full_flux'])
sn1 = psi0 / np.sqrt(np.maximum(phi0, 1e-12)); print('single images: highest S/N', np.sort(sn1)[::-1][:5].round(2), 'positive share %.2f' % (sn1 > 0).mean(), 'chi2 of fluxes about the stack flux, per image: %.2f' % np.mean((psi0 - fl * phi0) ** 2 / np.maximum(phi0, 1e-12)))
night = np.floor(t - 1 / 3).astype(int); share = lambda lab_: sorted([(float(psi0[lab_ == u].sum() / psi0.sum()), float(phi0[lab_ == u].sum() / phi0.sum()), str(u), int((lab_ == u).sum())) for u in np.unique(lab_)], reverse=True)
sn_, sf = share(night), share(Z['fcq']); print('nights', len(sn_), 'largest shares of the sum (share of signal, share of weight, night, images):', [(round(a, 3), round(b, 3), c, d) for a, b, c, d in sn_[:4]])
print('field_chip_quadrant (share of signal, share of weight, images):', [(c, round(a, 3), round(b, 3), d) for a, b, c, d in sf])
out['shares'] = dict(nights=sn_[:10], n_nights=len(sn_), fcq=sf, top5_single_sn=np.sort(sn1)[::-1][:5].tolist(), positive_share=float((sn1 > 0).mean()))
# ---- test 3: motion inside the best season
def centroid(S):
    k = R <= 4; f = lambda q: (q[0] * np.exp(-((GE[k] - q[1]) ** 2 + (GN[k] - q[2]) ** 2) / 2 / q[3] ** 2) + q[4] - S[k]); j = np.unravel_index(np.where(R <= 4, S, -9).argmax(), S.shape)
    q = least_squares(f, [S[j], GE[j], GN[j], 1.3, 0.], bounds=([0, -4, -4, .5, -3], [200, 4, 4, 4, 3])).x; return q
wt = {s: phi0[seas == s].sum() for s in np.unique(seas)}; sb = max(wt, key=wt.get); idx = np.where(seas == sb)[0]; cw = np.cumsum(phi0[idx]) / phi0[idx].sum(); out['T3'] = dict(season=int(sb), blocks=[])
print('T3: season %d, %d images' % (sb, len(idx)))
for b in range(3):
    ii = idx[(cw > b / 3) & (cw <= (b + 1) / 3 + 1e-12)]; m = np.zeros(n, bool); m[ii] = True; r, S = stat(m); q = centroid(S); ue, un = Z['ue'][ii].mean(), Z['un'][ii].mean(); nrm = np.hypot(ue, un); ue, un = ue / nrm, un / nrm
    err = q[3] / max(q[0], 1e-3); al = q[1] * ue + q[2] * un; ac = -q[1] * un + q[2] * ue
    d = dict(images=int(len(ii)), mjd_from=float(t[ii].min() - 2400000.5), mjd_to=float(t[ii].max() - 2400000.5), mjd_mean=float(np.average(t[ii], weights=phi0[ii]) - 2400000.5), A_exact=r['A_exact'], peak=float(q[0]), E=float(q[1]), N=float(q[2]), sigma=float(q[3]), err=float(err), along=float(al), across=float(ac), rate_arcsec_day=float(Z['rate'][ii].mean()))
    out['T3']['blocks'].append(d); print('  block %d: %d images, MJD %.0f to %.0f, S/N at exact place %.2f, fitted peak %.2f at E %+.2f N %+.2f (+-%.2f), along track %+.2f across %+.2f, width sigma %.2f", motion %.0f"/day' % (b + 1, len(ii), d['mjd_from'], d['mjd_to'], d['A_exact'], q[0], q[1], q[2], err, al, ac, q[3], d['rate_arcsec_day']))
B = out['T3']['blocks']; dr = B[2]['along'] - B[0]['along']; de_ = np.hypot(B[2]['err'], B[0]['err']); dtm = B[2]['mjd_mean'] - B[0]['mjd_mean']; out['T3']['drift_along'] = float(dr); out['T3']['drift_err'] = float(de_); out['T3']['days'] = float(dtm)
print('  drift along the track, first to last block: %+.2f +- %.2f arcsec over %.0f days = %+.4f +- %.4f arcsec/day' % (dr, de_, dtm, dr / dtm, de_ / dtm))
json.dump(out, open(f'result_{lab}.json', 'w'), indent=1); np.savez(lib.W + f'maps_{lab}.npz', **{k.replace(' ', '_'): v for k, v in maps.items()})
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ks = list(maps); fig, ax = plt.subplots(2, (len(ks) + 1) // 2, figsize=(2.6 * ((len(ks) + 1) // 2), 5.6))
for a in ax.ravel(): a.axis('off')
for a, k in zip(ax.ravel(), ks): a.imshow(maps[k][:, ::-1], origin='lower', extent=(10, -10, -10, 10), cmap='gray', vmin=-3, vmax=max(6, .7 * maps[k].max())); a.set_title('%s\nn %d, S/N %.1f (exp %.1f)' % (k, out[k]['images'], out[k]['A_exact'], out[k]['expected']), fontsize=7); a.axis('on'); a.tick_params(labelsize=6)
fig.suptitle(f'{lab}: stack along the orbit, no fitting; offsets in arcsec, east left', fontsize=9); fig.tight_layout(); fig.savefig(f'maps_{lab}.png', dpi=70)
