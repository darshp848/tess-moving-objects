"""Peak 4: star-subtracted Pan-STARRS nights that did not pass, added at the exact place. Rule in RULES.txt.  python diff4sum.py MAPS_DIR OUT"""
import sys, glob, json, pickle, math, numpy as np, night, ps1nights_lib as L
from scipy.ndimage import map_coordinates
d, out = sys.argv[1:3]; P = {int(p['image'].split('-')[2]) for p in json.load(open('../../results/archive/p4_positions.json')) if p['image'].startswith('ps1')}
M = {int(f.split('_')[-1][:-4]): pickle.load(open(f, 'rb')) for f in glob.glob(d + '/df_p4_*.pkl')}; pos = {}
for nm in ('peak4_orbit', 'peak4_orbit3'):
    L.setup('p4', f'../../results/archive/{nm}.json')
    for n, m in M.items(): pos.setdefault(n, []).append(night.place(m[3]['jd_mid'], 'F51')[:2])
def total(sel, e, q, exclude=None):
    a = b = 0; v = []
    for n in sel:
        Z, den, ax, o = M[n]; g = ax[1] - ax[0]; c = (len(ax) - 1) / 2; E0, N0 = night.off(*pos[n][0], *pos[n][1]); y, x = [[(N0 + q) / g + c]], [[(E0 + e) / g + c]]; k = float(map_coordinates(den, [y[0], x[0]], order=1)[0]); z = float(map_coordinates((Z - o['zero']) / o['scale'], [y[0], x[0]], order=3)[0])
        if k < .5 * np.median(den[den > 0]): continue
        w = math.sqrt(k) / o['scale']; a += w * z; b += w * w; v.append((n, z, w))
    return (a / math.sqrt(b), a / b, math.sqrt(b), v) if b else (0, 0, 0, [])
rng = np.random.default_rng(5); R = {}
for nm, sel in (('did_not_pass', sorted(n for n in M if n not in P)), ('passed', sorted(n for n in M if n in P))):
    s = total(sel, 0, 0); c = []
    while len(c) < 1000:
        e, q = rng.uniform(-55, 55, 2)
        if math.hypot(e, q) > 6:
            t = total(sel, e, q); c.append(t[0]) if t[2] > .7 * s[2] else None
    c = np.array(c); print(nm, len(s[3]), 'nights: S/N %.2f, brightness %.2f +- %.2f of r 22.35, expected S/N %.1f; shifted places median %.2f scatter (68%%) %.2f, as high %d of 1000, highest %.1f' % (s[0], s[1], 1 / s[2], s[2], np.median(c), (np.percentile(c, 84) - np.percentile(c, 16)) / 2, (c >= s[0]).sum(), c.max()))
    for v in s[3]: print('   ', M[v[0]][3]['utc'][:10], M[v[0]][3]['filt'], 'at the exact place %.1f expected %.1f' % v[1:], 'orbit3 - orbit offset', [round(float(x), 2) for x in night.off(*pos[v[0]][0], *pos[v[0]][1])])
    R[nm] = dict(sn=s[0], brightness=s[1], brightness_error=1 / s[2], expected=s[2], as_high_of_1000=int((c >= s[0]).sum()), scatter_shifted=float((np.percentile(c, 84) - np.percentile(c, 16)) / 2), nights=[dict(night=v[0], utc=M[v[0]][3]['utc'], filt=M[v[0]][3]['filt'], sn_at_place=v[1], expected=v[2]) for v in s[3]])
json.dump(R, open(out, 'w'), indent=0, default=float)
