"""Session G: step 1 of worker E's rule in the viewer pixels for one image of a batch peak (cloud ellipse from the TESS track alone).
batch_pix.py KEY IMAGE [N_SHIFT]  Uses the p2 fork's p2_lib.step1 (S/N map, other-night check, width, depth). With N_SHIFT, the same search at that many
places shifted by 2.5 to 4 times the ellipse (chance rate). Prints depth, sources that pass, their Gaia-tied places and magnitudes."""
import sys, pickle, numpy as np, p2_lib as L
L.W = '/root/work/g_b/'; L.pix.D = L.W + 'img/'
import os; os.makedirs(L.pix.D, exist_ok=True)
k, want = sys.argv[1], sys.argv[2]; ns = int(sys.argv[3]) if len(sys.argv) > 3 else 0
S, im = pickle.load(open(L.W + k + '.pkl', 'rb'))
for i, mj, b, (ra, de) in im:
    if i[:17] != want: continue
    a0, d0 = np.median(ra), np.median(de); C = np.cov(np.array([(ra - a0) * np.cos(np.radians(d0)), de - d0]) * 3600) + 4 * np.eye(2); w = np.sqrt(np.linalg.eigvalsh(C))
    print(k, i, b, 'mjd %.5f centre %.5f %.5f axes %.1f x %.1f' % (mj, a0, d0, w[1], w[0]), flush=True); r = L.step1(i, a0, d0, C)
    if r is None: print('  not in the viewer list at this place'); continue
    I = r['I']; print('  ccd', r['me'], 'fwhm %.2f arcsec' % (I.sig * 2.355 * L.PS), 'zp', I.zp(), 'exptime', I.hd.get('EXPTIME'), '5 sigma depth %s' % (I.depth5(),), 'other nights', len(r['ot']))
    print('  peaks S/N>=5 in ellipse: %d ; pass step 1: %d' % (len(r['all']), len(r['cand'])))
    for c in sorted(r['all'], key=lambda c: c['chi2']):
        f = c['fit']; print('    E %.1f N %.1f chi2 %.2f S/N %.1f other nights max %.1f of %d' % (c['E'], c['N'], c['chi2'], c['sn'], c['other_max'], c['other_n']), 'fit S/N %.1f width ratio %.2f' % (f['sn'], f['width_ratio']) if f else 'no fit', 'PASS' if c in r['cand'] else '')
    for c in r['cand']:
        f = c['fit']; z, _ = I.zp(); mag = z - 2.5 * np.log10(f['flux'] / float(I.hd['EXPTIME'])) if z else None; print('    PASS source: RA %.6f Dec %.6f mag %s %s' % (f['ra'], f['dec'], None if mag is None else round(float(mag), 2), b))
    if ns:
        rng = np.random.default_rng(3); n = 0; cache = {}
        for _ in range(ns):
            a = rng.uniform(0, 2 * np.pi); d = rng.uniform(2.5, 4.) * w[1]; q = L.step1(i, a0, d0, C, off=(d * np.cos(a), d * np.sin(a)), log=lambda *x: None); n += bool(q and q['cand'])
        print('  shifted places with a passing source: %d of %d' % (n, ns))
    pickle.dump(dict(im=i, mjd=mj, band=b, a0=a0, d0=d0, C=C, cand=r['cand'], all=r['all'], depth=I.depth5()), open(L.W + 'step1_%s_%s.pkl' % (k, i), 'wb'))
