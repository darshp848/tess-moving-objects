"""C73 (A34) at Mt Lemmon: the sum of a night at places written before (open/pred/C73-lemmon.md). Uses css.py of branch archive-hunt.
c73_g96_look.py LIST.json NIGHT RADIUS OUT.json (radius 0.3 = the place itself; G expected 22.5)"""
import sys, os, json, numpy as np
A = os.environ['ARCHIVE_TOOLS']; sys.path.insert(0, A); os.chdir(A); src = open('css.py').read().replace('/tmp/claude-0/s/710951617327/scratchpad/css/', os.environ['OPEN_WORK'] + '/c73g/cut/').replace('zc = search(ig)', 'zc = np.concatenate([search(ig[i:i + 40]) for i in range(0, len(ig), 40)])'); import types; css = types.ModuleType('css'); css.__file__ = A + '/css.py'; exec(compile(src, 'css.py', 'exec'), css.__dict__)
lf, nt, rad, out = sys.argv[1:5]; L = [o for o in json.load(open(lf)) if o['utc'].startswith(nt)]; J = np.array([o['mjd'] for o in json.load(open(lf))]); 
for o in L: o['jd_mid'] = o['mjd'] + 2400000.5; k = css.fix(o['jd_mid'], o['product']); print(o['utc'], o['product'][-50:], 'date shift', k - o['jd_mid'], 'sigma', o['sig'])
P = [(o['ra'], o['dec']) for o in L]
def where(j): return np.full(len(j), P[0][0] + np.where(abs(j - L[0]['jd_mid']) > 1, .02, 0)), np.full(len(j), P[0][1])      # 5 au: moves 1 arcmin or more a day, so any other night is free
r = css.night(L, P, where, rad=float(rad), save=os.environ['OPEN_WORK'] + f'/c73g/ctl_{nt}_{rad}.npz'); fl = 10 ** (-.4 * (22.6 - 22)); r['sn_expected_G22.6'] = round(fl / r['err_exact'], 2) if 'err_exact' in r else None
if r['state'] == 'ok': z = np.load(os.environ['OPEN_WORK'] + f'/c73g/ctl_{nt}_{rad}.npz'); q = z['f'][1:] / z['e'][1:]; r['controls_fixed'] = [int((q >= r['sn_exact']).sum()), len(q)]; r['controls_search'] = [int((z['z'] >= r['sn']).sum()), len(z['z'])]
json.dump(r, open(out, 'w'), indent=0, default=float); print(json.dumps(r, default=float)[:2500])
