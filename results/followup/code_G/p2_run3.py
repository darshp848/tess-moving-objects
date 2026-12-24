"""Step 1 at a predicted place: p2_run3.py IMAGE MJD RA DEC sdE sdN corr [extra_arcsec]. 50 shifted places as control."""
import sys, pickle, numpy as np, p2_lib as L, p2_field as Fd
im = sys.argv[1]; mj, a0, d0, se, sn, co = map(float, sys.argv[2:8]); ex = float(sys.argv[8]) if len(sys.argv) > 8 else .2
C = np.array([[se * se, co * se * sn], [co * se * sn, sn * sn]]) + ex**2 * np.eye(2); w = np.sqrt(np.linalg.eigvalsh(C)); half = int(min(700, max(250, 3 * w[1] / L.PS + 150)))
F = Fd.Field(im, a0, d0, half); I = F.I; print(im, 'ccd', F.me, 'star fwhm %.2f arcsec' % (I.sig * 2.355 * L.PS), 'cutout', I.shape, 'other nights', len(F.ot), [(i[4:10], b) for i, b, J in F.ot])
c = F.cands(C, every=True); ok = [x for x in c if x['ok']]; print('  peaks S/N >= 5 in the 95%% ellipse: %d; step-1 passes: %d' % (len(c), len(ok)))
for x in c: print('    E %.2f N %.2f chi2 %.2f S/N %.1f other max %.1f of %d width ratio %s fit S/N %s %s' % (x['dE'], x['dN'], x['chi2'], x['sn'], x['other_max'], x['other_n'], x['fit'] and round(x['fit']['width_ratio'], 2), x['fit'] and round(x['fit']['sn'], 1), 'PASS' if x['ok'] else ''))
at = I.at(a0, d0, 1.0); print('  S/N within 1 arcsec of the exact place:', at, '; other nights there:', [round(J.at(a0, d0)[0], 1) for i, b, J in F.ot if J.at(a0, d0)])
rng = np.random.default_rng(3); n = k = 0; lim = (half - 30) * L.PS
while n < 50:
    o = rng.uniform(-lim, lim, 2)
    if o @ np.linalg.inv(C) @ o < 30 or not F.covered(C, o, 5.99): continue
    n += 1; k += len(F.cands(C, o)) > 0
print('  shifted places with a step-1 pass: %d of 50' % k)
for x in ok:
    J = L.Img(F.me[1][0], F.me[1][1], x['ra'], x['dec'], 500); f = J.fit(*[float(v) for v in (np.array(J.w.all_world2pix(x['ra'], x['dec'], 0)) - [J.x0, J.y0])]); t = L.tie(J, x['ra'], x['dec'], L.epoch_year(mj), rad=.04)
    print('    PASS: WCS RA %.6f Dec %.6f centroid err %.3f; Gaia tie dE %.3f dN %.3f scatter %.3f stars %d -> RA %.6f Dec %.6f flux %.0f fitS/N %.1f' % (f['ra'], f['dec'], np.hypot(f['ex'], f['ey']) * L.PS / 1.414, *t, f['ra'] + t[0] / 3600 / np.cos(np.radians(d0)), f['dec'] + t[1] / 3600, f['flux'], f['sn']), flush=True)
