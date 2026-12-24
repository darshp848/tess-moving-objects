"""One more try for the nights SkyBoT did not answer. python sb1.py s17"""
import sys, json, subprocess
nm = sys.argv[1]; f = f'../../results/archive/{nm}_skybot.json'; R = json.load(open(f)); bad = [r['image'] for r in R if r['n_in_0p6deg'] is None]; print('no answer:', bad)
if bad:
    P = [p for p in json.load(open(f'../../results/archive/{nm}_positions.json')) if p['image'] in bad]; json.dump(P, open('../../results/archive/tmpsb_positions.json', 'w')); subprocess.run([sys.executable, 'skybot.py', 'tmpsb', '/tmp/tmpsb.json']); N = {r['image']: r for r in json.load(open('/tmp/tmpsb.json'))}; R = [N.get(r['image'], r) for r in R]; json.dump(R, open(f, 'w'), indent=0)
import os; os.path.exists('../../results/archive/tmpsb_positions.json') and os.remove('../../results/archive/tmpsb_positions.json')
print(nm, 'nights', len(R), 'answered', sum(r['n_in_0p6deg'] is not None for r in R), 'known objects in the circles', [r['n_in_0p6deg'] for r in R], 'within 180":', [(r['image'], v['Name'], v['d (arcsec)']) for r in R for v in r['within_180arcsec'] or []])
