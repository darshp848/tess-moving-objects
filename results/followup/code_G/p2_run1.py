"""Blind step 1 on one image of p2 in E's 12:08 ellipse. p2_run1.py IMAGE"""
import sys, pickle, numpy as np, p2_lib as L
S, im = pickle.load(open('/root/work/fu13/p2.pkl', 'rb'))
for i, mj, b, (ra, de) in im:
    if i[:17] != sys.argv[1]: continue
    a0, d0 = np.median(ra), np.median(de); C = np.cov(np.array([(ra - a0) * np.cos(np.radians(d0)), de - d0]) * 3600) + 4 * np.eye(2); w = np.sqrt(np.linalg.eigvalsh(C))
    print(i, b, 'mjd %.5f centre %.5f %.5f axes %.1f x %.1f' % (mj, a0, d0, w[1], w[0]), flush=True); r = L.step1(i, a0, d0, C); I = r['I']
    print('  ccd', r['me'], 'star sigma %.2f px (fwhm %.2f arcsec)' % (I.sig, I.sig * 2.355 * L.PS), 'zp', I.zp(), 'exptime', I.hd.get('EXPTIME'), '5 sigma depth %s' % I.depth5(), 'other nights', len(r['ot']), [(o[0][4:10], o[1]) for o in r['ot']])
    iv = np.linalg.inv(C); cd = np.cos(np.radians(d0)); m = (np.einsum('...i,ij,...j', np.stack([(I.R - a0) * cd * 3600, (I.Dc - d0) * 3600], -1), iv, np.stack([(I.R - a0) * cd * 3600, (I.Dc - d0) * 3600], -1)) < 5.99); print('  masked share of ellipse %.3f, ellipse px %d, highest S/N in ellipse %.1f' % (I.bad[m].mean(), m.sum(), I.G[m].max()))
    print('  peaks S/N>=5 in ellipse: %d ; pass step 1: %d' % (len(r['all']), len(r['cand'])))
    for c in sorted(r['all'], key=lambda c: c['chi2']):
        f = c['fit']; print('    E %.1f N %.1f chi2 %.2f S/N %.1f other nights max %.1f of %d' % (c['E'], c['N'], c['chi2'], c['sn'], c['other_max'], c['other_n']), 'fit S/N %.1f width ratio %.2f' % (f['sn'], f['width_ratio']) if f else 'no fit', 'PASS' if c in r['cand'] else '')
    for c in r['cand']:
        f = c['fit']; t = L.tie(I, c['ra'], c['dec'], L.epoch_year(mj)); z, k = I.zp(); mag = z - 2.5 * np.log10(f['flux'] / float(I.hd['EXPTIME'])) if z else None
        print('    PASS source: WCS RA %.6f Dec %.6f, centroid error %.3f arcsec; Gaia tie dE %.3f dN %.3f scatter %.3f stars %d -> RA %.6f Dec %.6f; mag %s %s' % (f['ra'], f['dec'], np.hypot(f['ex'], f['ey']) * L.PS / 1.414, *t, f['ra'] + t[0] / 3600 / cd, f['dec'] + t[1] / 3600, None if mag is None else round(float(mag), 2), b))
    pickle.dump(dict(im=i, mjd=mj, band=b, a0=a0, d0=d0, C=C, cand=r['cand'], all=r['all'], sig=I.sig, depth=I.depth5()), open(L.W + 'step1_%s.pkl' % i, 'wb'))
