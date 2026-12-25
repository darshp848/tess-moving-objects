"""Write the tables of the paper as LaTeX, straight from the fit and the position files, so that no number is typed by hand."""
import csv, glob, json, math, os
import numpy as np
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; H = os.path.dirname(os.path.abspath(__file__)) + '/'
fit = json.load(open(H + 'orbits_fit.json')); der = json.load(open(H + 'derived.json')); best = json.load(open(H + 'tess_best.json'))
OBJ = sorted(fit, key=lambda k: int(k[1:])); R = list(csv.DictReader(open(H + 'residuals.csv', encoding='utf-8'))); L = list(csv.DictReader(open(H + 'loo.csv', encoding='utf-8')))
HEAD = '% Written by mktables.py; do not edit.\n'


def unc(v, s, most=6):
    """12.3456 with error 0.0012 -> 12.3456(12)"""
    m = math.floor(math.log10(s)); two = s / 10 ** m < 1.95      # two digits of the error only when it starts with 1
    d = min(most, max(0, (1 if two else 0) - m)); k = round(s * 10 ** d)
    return f'{v:.{d}f}({max(1, k)})'


def sgn(x, n):
    x = round(x, n) + 0.0; return f'{x:.{n}f}'.replace('-', '$-$')


rows = []
for k in OBJ:
    o = fit[k]; s = o['sd']
    rows.append(' & '.join([k, unc(o['a'], s['a']), unc(o['e'], s['e']), unc(o['i'], s['i']), unc(o['node'], s['node']), unc(o['peri'], s['peri']), unc(o['M'], s['M']), unc(o['q'], s['q']), f"{o['first'][:4]}--{o['last'][2:4]}", f"{o['positions']}/{o['nights']}", f"{o['chi2']:.1f}/{o['dof']}"]))
open(P + 'tab_orbits.tex', 'w', encoding='utf-8', newline='\n').write(HEAD + ' \\\\\n'.join(rows) + '\n')

# TESS detections: blind first peaks, then peaks of ordinary searches near a place written down before (data/objects_facts.md)
T = {'A1': ('S23 (10.2)', 'S50 (6.7)'), 'A2': ('S17 (8.6)', 'S43 (8.0), S57 (10.2)'), 'A5': ('S7 (8.4)', 'S34 (8.2), S61 (6.8)\\tablenotemark{a}'), 'A11': ('S18 (9.6)', 'S58 (15.1), S85 (8.0)'), 'A13': ('S20 (7.3), S47 (8.3)', '\\nodata'),
     'A14': ('S20 (13.1), S47 (12.0)', '\\nodata'), 'A19': ('S9 (9.9)', 'S35 (11.3), S62 (16.6), S89 (14.7)'), 'A24': ('S1 (9.0)', 'S28 (8.1), S69 (8.8)'), 'A27': ('S3 (11.7)', '\\nodata'), 'A32': ('S10 (8.2), S37 (10.1)', '\\nodata'),
     'A35': ('S69 (8.4)', '\\nodata\\tablenotemark{b}'), 'A36': ('S83 (8.5)', '\\nodata\\tablenotemark{b}')}
CODE = {'W84': 'D', 'T14': 'C', 'F51': 'P', '695': 'B', 'U90': 'Y', '645': 'S', 'I41': 'Z', 'X11': 'V', '809': 'E', 'G96': 'M'}; ORDER = 'DCPBYSZVEM'
def rr(k):
    y = {}
    for r in R:
        if r['object'] == k and r['mag'] and r['band'] in ('r', 'Pr', 'Sr', 'R'): y.setdefault(r['time'][:4], []).append(float(r['mag']))
    v = sorted(f'{np.median(w):.1f}' for w in y.values()); return v[0] if v[0] == v[-1] else f'{v[0]}--{v[-1]}'


rows = []
for k in OBJ:
    b, q = best[k], der[k]; assert f"S{b['sector']} ({b['z']:.1f})" in T[k][0], (k, b['sector'], b['z'])
    rh = f"{q['rh_min']:.1f}--{q['rh_max']:.1f}"; D = q['D_km']; tel = ''.join(sorted({CODE[s] for s in fit[k]['stations']}, key=ORDER.index))
    rows.append(' & '.join([k, T[k][0], T[k][1], f"{b['rate']:.1f}", rh, tel, rr(k), f"{q['Hr']:.1f}", '--'.join(f'{round(x / u) * u}' for x in D for u in [5 if x < 100 else 10])]))
open(P + 'tab_tess.tex', 'w', encoding='utf-8', newline='\n').write(HEAD + ' \\\\\n'.join(rows) + '\n')

# every position
rows = []; pos = {}
for f in glob.glob(H + 'psv/*.psv'):
    h = None
    for l in open(f, encoding='utf-8'):
        if l[0] in '#!': continue
        c = l.rstrip('\n').split('|')
        if c[0].strip() == 'permID': h = [x.strip() for x in c]; continue
        q = dict(zip(h, [x.strip() for x in c])); pos[(q['trkSub'], q['obsTime'], q['stn'])] = q
last = None
for r in R:
    q = pos[(fit[r['object']]['trkSub'], r['time'], r['stn'])]; m = f"{float(q['mag']):.2f}" if q.get('mag') else '\\nodata'; bd = q['band'][-1] if q.get('band') and q.get('mag') else '\\nodata'
    t = r['time'].replace('T', ' ').rstrip('Z'); star = '\\tablenotemark{a}' if 'added' in r['file'] else ''
    rows.append(' & '.join([(r['object']) + star, t, f"{float(q['ra']):.6f}", sgn(float(q['dec']), 6), f"{float(q['rmsRA']):.3f}", f"{float(q['rmsDec']):.3f}", m, bd, r['stn'], sgn(float(r['dra']), 2), sgn(float(r['ddec']), 2)]))
open(P + 'tab_positions.tex', 'w', encoding='utf-8', newline='\n').write(HEAD + ' \\\\\n'.join(rows) + '\n')

n = np.array([[float(r['dra']) / float(r['era']), float(r['ddec']) / float(r['edec'])] for r in R]); dist = np.array([float(r['dist']) for r in L]); chi = sum(o['chi2'] for o in fit.values()); dof = sum(o['dof'] for o in fit.values())
mac = dict(NPos=len(R), NNight=len(L), NIn=sum(int(r['within2sigma']) for r in L), LooMed=f'{np.median(dist):.2f}', LooMax=f'{dist.max():.2f}', ResSig=f'{np.sqrt((n ** 2).mean()):.2f}', ResMax=f'{abs(n).max():.1f}', ChiTot=f'{chi:.0f}', DofTot=dof,
           NAdded=sum('added' in r['file'] for r in R), RmsMin=f"{min(o['rms_arcsec'] for o in fit.values()):.2f}", RmsMax=f"{max(o['rms_arcsec'] for o in fit.values()):.2f}", ArcMin=f"{min(o['arc_yr'] for o in fit.values()):.1f}", ArcMax=f"{max(o['arc_yr'] for o in fit.values()):.1f}")
open(P + 'numbers.tex', 'w', encoding='utf-8', newline='\n').write(HEAD + ''.join(f'\\newcommand{{\\{k}}}{{{v}}}\n' for k, v in mac.items())); print(mac)
for f in ('tab_orbits', 'tab_tess'): print(open(P + f + '.tex', encoding='utf-8').read())
print({k: round(fit[k]['arc_yr'], 1) for k in OBJ}); print(open(P + 'tab_positions.tex', encoding='utf-8').read()[:500])
