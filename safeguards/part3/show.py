"""one-line summaries of the JSON files"""
import json, glob, os, sys
for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/g12_*.json')):
    d = json.load(open(f)); A = [r for r in d['all'] if 'median_over_F' in r]; s = [r for r in A if r['median_over_F'] > 5 * r['err_over_F']]
    print(d['name'], 'F', round(d['F_json'], 2), 'own', d['own']['total'], '| G1', d['G1'], 'frac300', d['largest_frac_above_300F'], 'not cov', d['not_covered'], '| max median %.2f+-%.2f %d%s %s' % tuple(d['brightest_median'][k] for k in ('median_over_F', 'err_over_F', 'ccd', 'output', 'orient')), '| best day %.0f %d%s %s at %.2f' % tuple(d['brightest_day'][k] for k in ('best_day_over_F', 'ccd', 'output', 'orient', 'best_day_btjd')), '| over 5 sigma:', [(r['ccd'], r['output'], r['orient'], r['median_over_F'], r['err_over_F']) for r in s], '| G2', d['G2'], d['own']['sides'], 'spread', d['own']['null_spread'])
