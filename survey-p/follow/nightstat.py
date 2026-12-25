"""For each measured night: usable share of the region, highest S/N in it, and the S/N expected for some brightnesses. python survey-p/follow/nightstat.py P6 P7 P8"""
import sys, pickle
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
for nm in sys.argv[1:]:
    P = json.load(open(out(nm) / 'cloud.json')); R = []; lo, hi = P['V'] + .45 - .8, P['V'] + .45 - .18
    for f in sorted((fi.W / 'nights').glob(f'{nm}_0_0_*')):
        n = pickle.load(open(f, 'rb'))
        if isinstance(n, str): print(nm, f.stem, n); continue
        m = region_mask(n['E'], n['N'], n['X'], n['Y'])
        if m is None: continue
        z, e = n['z'][m], n['e'][m]; u = float(np.isfinite(z).mean()); ex = lambda g: round(5 * 10 ** (.4 * (n['depth5'] - g)), 1); R.append(dict(utc=n['utc'], archive=n['archive'], usable=round(u, 2), depth5=n['depth5'], highest_sn=round(float(np.nanmax(z)), 1) if u else None, expected=[ex(hi), ex(lo)], expected_0p7_fainter=ex(P['V'] + .7))); print(nm, R[-1])
    dump(out(nm) / 'nightstat.json', dict(V_likely=[round(lo, 2), round(hi, 2)], nights=R))
