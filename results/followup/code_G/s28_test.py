"""Session G: one predicted place of the S28 z 14.9 object in a viewer image, by the rule in s0028_1_3_rules_G.txt.
s28_test.py IMAGE RA DEC SIG_LONG SIG_SHORT [PA_DEG] [NSHIFT]   Ellipse axes in arcsec (1 sigma; 0.3 arcsec is added), long axis at PA (default: E-W)."""
import sys, numpy as np, p2_lib as L
L.W = '/root/work/g_b28/'; L.pix.D = L.W + 'img/'
im = sys.argv[1]; ra, de, a, b = map(float, sys.argv[2:6]); pa = np.radians(float(sys.argv[6])) if len(sys.argv) > 6 else np.radians(90.); ns = int(sys.argv[7]) if len(sys.argv) > 7 else 50
u = np.array([np.sin(pa), np.cos(pa)]); v = np.array([-u[1], u[0]]); C = (a * a + .09) * np.outer(u, u) + (b * b + .09) * np.outer(v, v); r = L.step1(im, ra, de, C)
if r is None: print(im, 'not in the viewer list at this place'); sys.exit()
I = r['I']; print(im, 'ccd', r['me'][1][:2], 'fwhm %.2f arcsec' % (I.sig * 2.355 * L.PS), 'other nights', len(r['ot']), '| peaks S/N>=5 in the ellipse: %d, pass: %d' % (len(r['all']), len(r['cand'])), '| S/N at the exact place:', I.at(ra, de))
for c in sorted(r['all'], key=lambda c: c['chi2']):
    f = c['fit']; print('   E %.2f N %.2f chi2 %.2f S/N %.1f other nights max %.1f of %d' % (c['E'], c['N'], c['chi2'], c['sn'], c['other_max'], c['other_n']), 'fit S/N %.1f width %.2f RA %.6f Dec %.6f' % (f['sn'], f['width_ratio'], f['ra'], f['dec']) if f else '', 'PASS' if c in r['cand'] else '')
rng = np.random.default_rng(4); n = 0; R = 4 * max(a, 3.)
for _ in range(ns):
    t = rng.uniform(0, 2 * np.pi); d = rng.uniform(1.5, 4) * R; q = L.step1(im, ra, de, C, off=(d * np.cos(t), d * np.sin(t)), log=lambda *x: None); n += bool(q and q['cand'])
print('   shifted places with a passing source: %d of %d' % (n, ns))
