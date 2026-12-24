"""Any row in SkyDex's distant-object files that gives a place within 0.01 deg of one of signal 3's measured places?
Decimal degrees and hours-minutes-seconds. Tested on a place taken from one of those files."""
import json, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); T = json.load(open('skydex_tree.json'))
K = re.compile(r'tno|centaur|kbo|trans-?neptun|gct\d|gct-|dtn\d|pbt\d|sednoid|plutino|dwarf-planet|kuiper|p9c|planet-nine|tess-moving|outer-solar|distant-object|trojan|decam-(archive|nsc)|minor-planet|mpc-|archival|itf|astrometry', re.I)
F = [x for x in T['tree'] if x['type'] == 'blob' and K.search(x['path']) and re.search(r'\.(csv|json|md|psv|tsv|txt)$', x['path'], re.I) and x['size'] < 900_000]
P = np.array([[194.730710, 24.709382], [194.478908, 24.828043], [193.510726, 24.931951], [196.553749, 23.804177], [196.140397, 24.143535], [197.300249, 23.097351], [197.308150, 22.836827], [200.537691, 22.166594], [198.800931, 22.697414], [203.93345, 20.77095]])
C = np.array([[221.3717593, -19.3058480]]); A = np.vstack([P, C]); dec = re.compile(r'(?<![\d.])([-+]?\d{1,3}\.\d{3,})'); sx = re.compile(r'(?<!\d)(1[23])[ :h](\d\d)[ :m](\d\d(?:\.\d+)?)[s|, ]*\+?(2\d)[ :d](\d\d)[ :m](\d\d(?:\.\d+)?)')


def look(x):
    if time.time() - T0 > 48: return x['path'], None
    try: t = urllib.request.urlopen(urllib.request.Request('https://raw.githubusercontent.com/macrogrants/skydex/main/' + urllib.parse.quote(x['path']), headers={'User-Agent': 'python-urllib'}), timeout=15).read().decode('utf-8', 'replace')
    except Exception: return x['path'], None
    v = np.array([float(q) for q in dec.findall(t)] or [0.]); out = []
    for k in (1, 2, 3):                                                        # Dec is the next number, or up to two later (errors between)
        if len(v) > k:
            for j, (a, d) in enumerate(A):
                for i in np.where((np.abs(v[:-k] - a) < .01) & (np.abs(v[k:] - d) < .01))[0]: out.append((j, v[i], v[i + k]))
    for m in sx.findall(t):
        a, d = 15 * (float(m[0]) + float(m[1]) / 60 + float(m[2]) / 3600), float(m[3]) + float(m[4]) / 60 + float(m[5]) / 3600
        out += [(j, round(a, 5), round(d, 5)) for j, q in enumerate(A) if abs(q[0] - a) < .01 and abs(q[1] - d) < .01]
    return x['path'], sorted(set(out))


with ThreadPoolExecutor(8) as ex: Z = list(ex.map(look, F))
print(len(F), 'files; not read', sum(m is None for _, m in Z), f'; {time.time() - T0:.0f} s'); n = 0
for p, m in Z:
    for j, a, d in m or []:
        if j == len(P): n += 1
        else: print('  NEAR place', j, a, d, p)
print('test place found in', n, 'rows')
