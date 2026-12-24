"""Mean offset of the Mt Lemmon light from the predicted places, by year (a test of the orbit). python css_offsets.py NAME"""
import json, sys, numpy as np; D = json.load(open(f'../../results/archive/{sys.argv[1]}_css.json'))['nights']; X = [d for d in D if d.get('in_sum') and d['sn'] >= 3]; Y = {}
for d in X: Y.setdefault(d['night'][:4], []).append(d)
def m(L): e = np.array([max(1.44 * d['fwhm'] / 2.355 / d['sn'], .1) for d in L]); w = 1 / e ** 2; a = np.array([[d['dE'], d['dN']] for d in L]); c = (a * w[:, None]).sum(0) / w.sum(); return c, w.sum() ** -.5, float((((a - c) / e[:, None]) ** 2).sum()), 2 * len(L) - 2
for k in [*sorted(Y), 'all']: c, e, x, n = m(X if k == 'all' else Y[k]); print(k, 'nights', len(X if k == 'all' else Y[k]), 'E %+.2f N %+.2f +- %.2f' % (*c, e), 'chi2 %.1f / %d' % (x, n))
