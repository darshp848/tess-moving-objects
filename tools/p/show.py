"""Summary of one linker run on the screen."""
import json, sys, numpy as np
R = json.load(open(sys.argv[1])); P = R['peaks']; L = R['links']; N = R['shifts']
for k in ('real', 'rev', 'shift'):
    q = [r for r in L if r['kind'] == k and (k == 'rev' or not (r['ka'] or r['kb']))]; d = N if k == 'shift' else 1; c = np.array([r['c1'] for r in q]); print(k, 'both unmatched' if k != 'rev' else '', len(q) / d, 'with c1 below .01 .02 .05 .1:', [round(float((c < t).sum()) / d, 2) for t in (.01, .02, .05, .1)], 'and dV ok:', [round(sum(r['c1'] < t and r['dV'] is not None and abs(r['dV']) < .75 for r in q) / d, 2) for t in (.01, .02, .05, .1)])
print('REAL LINKS'); 
for r in sorted([r for r in L if r['kind'] == 'real'], key=lambda r: r['c1']): print(r['A'], r['B'], '|', r['ka'], '|', r['kb'], '| z', r['za'], r['zb'], 'c1 %.4f' % r['c1'], r['c1n'], 'dV', r['dV'], 'chi2 %.1f' % r['chi2'], 'r %.1f a %.1f e %.2f i %.1f' % (r['r'], r['a'], r['e'], r['i']))
