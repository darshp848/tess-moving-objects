"""Build fields.csv, known.csv, completeness.csv, completeness_v50.csv and counts.csv from the public repository's files.
Run:  python -X utf8 build_tables.py      (reads git objects only; first run fills a cache, see common.py)"""
import csv, io, math, re, collections
import numpy as np
from scipy.optimize import minimize
from common import *
recs, dup = load(); fd = json.loads(git('show', 'origin/lead:results/checks/fields_done.json'))
rows_csv = lambda ref: list(csv.DictReader(io.StringIO(git('show', ref))))


def write(name, rows):
    with open(OUT / name, 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(name, len(rows), 'rows')


# ------------------------------------------------------------------ fields.csv
C = {}
for ref in ('origin/survey-p:survey-p/allsky_1_41.csv', 'origin/survey-p:survey-p/fields_42_46.csv', 'origin/survey-p:survey-p/allsky_47_69.csv', 'origin/survey-p:survey-p/allsky_70_111.csv', 'origin/lead:FIELDS_ALL.csv'):
    for r in rows_csv(ref): C.setdefault((int(r['sector']), int(r['cam']), int(r['ccd'])), (r, ref))
OTHER = []           # full runs that collect.py does not read
for b, d, s in (('origin/linker', 'results/part-p', 'second look'), ('origin/survey-d', 'results/part-d/epoch2', 'second look'), ('origin/wider', 'results/part-wider', 'method test (wider)')):
    for f in ls(b, d):
        if re.fullmatch(r's0\d+_\d_\d(_slow)?\.json', Path(f).name):
            r = json.loads(git('show', f'{b}:{f}')); OTHER.append(dict(key=(r['sector'], r['cam'], r['ccd'], r['mode']), group=s, branch=b, path=f, r=r))
j = json.loads(git('show', 'origin/survey-c:results/followup/s0063_1_2_search.json')); j['frames'] = 'not in the files'
for n in ('fwd', 'rev'): j['count'][n] = {k: int(v) for k, v in j['count'][n].items()}
OTHER.append(dict(key=(63, 1, 2, 'fast'), group='second look', branch='origin/survey-c', path='results/followup/s0063_1_2_search.json', r=j))      # another file format


def wcs_center(k, x=1023.5, y=1023.5):
    """RA, Dec of a trimmed pixel from the TAN-SIP header kept in origin/known-desk:results/known-desk/meta (raw column = trimmed column + 44)."""
    h = {}
    for l in json.loads(git('show', f'origin/known-desk:results/known-desk/meta/s{k[0]:04}_{k[1]}_{k[2]}.json'))['wcs'].split('\n'):
        w = re.match(r'(\w+)\s*=\s*([-+.\dEe]+)\s*(/|$)', l)
        if w: h[w[1]] = float(w[2])
    u, v = x + 45 - h['CRPIX1'], y + 1 - h['CRPIX2']; sip = lambda c: sum(h.get(f'{c}_{i}_{n}', 0) * u**i * v**n for i in range(5) for n in range(5))
    U, V = u + sip('A'), v + sip('B'); xi, et = [math.radians(h[f'CD{i}_1'] * U + h[f'CD{i}_2'] * V) for i in (1, 2)]; a0, d0 = math.radians(h['CRVAL1']), math.radians(h['CRVAL2'])
    q = math.cos(d0) - et * math.sin(d0); return math.degrees(a0 + math.atan2(xi, q)) % 360, math.degrees(math.atan2(math.sin(d0) + et * math.cos(d0), math.hypot(xi, q)))


def ecl(ra, de):
    a, d, e = math.radians(ra), math.radians(de), math.radians(23.4392911); return math.degrees(math.atan2(math.sin(a) * math.cos(e) + math.tan(d) * math.sin(e), math.cos(a))) % 360, math.degrees(math.asin(math.sin(d) * math.cos(e) - math.cos(d) * math.sin(e) * math.sin(a)))


have = {q['key'][:3] for q in recs}; OTHER = [q for q in OTHER if q['key'][:3] not in have]; dev = []
META = set(ls('origin/known-desk', 'results/known-desk/meta'))
for k in sorted(have)[::6]:
    if f'results/known-desk/meta/s{k[0]:04}_{k[1]}_{k[2]}.json' in META and k in C: a, d = wcs_center(k); c = C[k][0]; dev.append(max(abs((a - float(c['ra']) + 180) % 360 - 180) * math.cos(math.radians(d)), abs(d - float(c['dec']))))
print('center from the header against the tables:', len(dev), 'fields, largest difference', round(max(dev), 4), 'deg')
NOTE = {(46, 1, 4): 'not in FIELDS.csv; worker D calls it a second epoch (survey-d:SURVEY-D.md:6), the report counts it as survey', (48, 1, 2): 'not in FIELDS.csv; the report counts it as survey',
        **{k: 'finished after the count of 18:19 UTC' for k in ((67, 1, 4), (89, 2, 1), (106, 1, 2))}, **{k: 'run by the linking session (branch linker); not read by search/collect.py' for k in ((47, 1, 1), (64, 2, 4), (65, 1, 1), (96, 1, 2))},
        (46, 3, 2): 'in part-d/epoch2, a folder that search/collect.py does not read', (63, 1, 2): 'kept in another file format, not read by search/collect.py', **{k: 'ecliptic test of session V, by its own words not a survey field' for k in ((44, 1, 1), (44, 1, 3))}}
name = dict(survey='survey', gates='test', epoch2='second look'); K = json.loads(git('show', 'origin/lead:results/checks/depth_by_field_summary.json')); KK = {m: K[m]['K'] for m in K}
v50 = lambda q: round(20.5 + 2.5 * math.log10(q['r']['depth']['sn'][2] / KK[q['key'][3]]), 2) if q and (q['r'].get('depth') or {}).get('sn') else ''
inrep = {tuple(x) for v in fd.values() for x in v}; F = collections.OrderedDict()
for q in recs + OTHER: F.setdefault(q['key'][:3], {})[q['key'][3]] = q
out = []
for k, m in sorted(F.items()):
    q = m.get('fast') or m['slow']; g = q['group']; c, ref = C.get(k, ({}, 'not in the files')); s, f = m.get('slow'), m.get('fast')
    if not c:
        a, d = wcs_center(k); l, b = ecl(a, d); c = dict(ra=round(a, 2), dec=round(d, 2), ecl_lon=round(l, 1), ecl_lat=round(b, 1)); ref = f'computed from the image header in known-desk:results/known-desk/meta/s{k[0]:04}_{k[1]}_{k[2]}.json'
    out.append(dict(sector=k[0], camera=k[1], ccd=k[2], ra_center=c.get('ra', 'not in the files'), dec_center=c.get('dec', 'not in the files'), ecl_lon=c.get('ecl_lon', ''), ecl_lat=c.get('ecl_lat', 'not in the files'), gal_lat=c.get('gal_lat', ''), set=name.get(g, g), fast='yes' if f else 'no', slow='yes' if s else 'no',
        in_report_count='yes' if k in inrep else 'no', images_used=q['r']['frames'], fast_fwd_z7p5=f['r']['count']['fwd']['7.5'] if f else '', fast_rev_z7p5=f['r']['count']['rev']['7.5'] if f else '', slow_fwd_z7p5=s['r']['count']['fwd']['7.5'] if s else '', slow_rev_z7p5=s['r']['count']['rev']['7.5'] if s else '',
        V50_fast_estimate=v50(f), V50_slow_estimate=v50(s), result_file=f"{q['branch'].removeprefix('origin/')}:{q['path']}", center_file=ref.removeprefix('origin/'), note=NOTE.get(k, '')))
write('fields.csv', out); print('  ', collections.Counter((r['set'], r['in_report_count'], r['fast'], r['slow']) for r in out))
print('   without center:', [(r['sector'], r['camera'], r['ccd']) for r in out if r['ra_center'] == 'not in the files'])
eps = math.radians(23.4392911); bad = []
for r in out:
    if r['ra_center'] == 'not in the files': continue
    a, d = math.radians(float(r['ra_center'])), math.radians(float(r['dec_center'])); b = math.degrees(math.asin(math.sin(d) * math.cos(eps) - math.cos(d) * math.sin(eps) * math.sin(a)))
    if abs(b - float(r['ecl_lat'])) > .15: bad.append((r['sector'], r['camera'], r['ccd'], round(b, 2), r['ecl_lat']))
print('   ecliptic latitude recomputed, off by more than 0.15 deg:', bad)
for g in ('survey', 'test'):
    for m in ('fast', 'slow'): x = np.array([float(r[f'V50_{m}_estimate']) for r in out if r['set'] == g and r[f'V50_{m}_estimate'] != '']); print('   V50 estimate', g, m, len(x), 'min/median/max', x.min(), np.median(x).round(2), x.max())
for m in ('fast', 'slow'): x = np.array([float(r[f'V50_{m}_estimate']) for r in out if r['set'] in ('survey', 'test')]); print('   survey+test', m, len(x), np.percentile(x, [0, 10, 25, 50, 75, 90, 100]).round(2), 'file:', K[m]['V50_percentiles_0_10_25_50_75_90_100'])

# ------------------------------------------------------------------ known.csv
S = [q for q in recs if q['group'] == 'survey']; com = lambda n: bool(re.match(r'^(\d*[CPDXAI]/|\d+[PDI]\b)', n)); num = lambda n: bool(re.match(r'^\(\d+\)', n)); kn = []
for q in S:
    for o in q['r']['known_in_range']:
        days = o['on_chip'][1] - o['on_chip'][0]
        if days < 20 or o['r'] < 4.5 or not o['V'] < 22.5: continue
        g = [h['z'] for h in q['r']['peaks']['fwd'] if h['good'] and o['name'] in [w['name'] for w in h.get('known') or []]]
        kn.append(dict(name=o['name'], sector=q['key'][0], camera=q['key'][1], ccd=q['key'][2], range=q['key'][3], V=o['V'], speed_px_day=round(o['rate'], 2), r_au=round(o['r'], 2), days_on_chip=round(days, 1), found=int((o['z'] or 0) >= 7.5), z=round(o['z'], 2) if o['z'] is not None else '',
            found_and_passes_cuts=int(max(g, default=0) >= 7.5), object_type='comet (from its name)' if com(o['name']) else 'numbered minor planet' if num(o['name']) else 'unnumbered minor planet', well_known_orbit='not in the files', result_file=f"{q['branch'].removeprefix('origin/')}:{q['path']}"))
kn.sort(key=lambda r: (r['range'], r['V'])); write('known.csv', kn)

# ------------------------------------------------------------------ completeness
def wilson(k, n, z=1.0):
    if not n: return '', ''
    p = k / n; a = 1 + z * z / n; b = p + z * z / 2 / n; c = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n); return round(max((b - c) / a, 0), 3), round(min((b + c) / a, 1), 3)
def crow(kind, field, rng, a, b, n, k, kc, src, note=''):
    lo, hi = wilson(k, n); return dict(kind=kind, field=field, range=rng, V_lo=a, V_hi=b, n=n, found=k, fraction=round(k / n, 3) if n else '', frac_lo_1sigma=lo, frac_hi_1sigma=hi, found_and_passes_cuts=kc, source=src, note=note)
cp = []
for m in ('fast', 'slow'):
    X = [r for r in kn if r['range'] == m]
    for kind, E in (('known, 0.25 mag bins', np.arange(17.5, 22.51, .25)), ('known, 0.5 mag bins', np.arange(17.5, 22.51, .5)), ("known, report's bins", [0, 20, 21, 21.5, 22, 22.5])):
        for a, b in zip(E[:-1], E[1:]):
            x = [r for r in X if a <= r['V'] < b]
            if x: cp.append(crow(kind, '130 survey fields', m, float(a), float(b), len(x), sum(r['found'] for r in x), sum(r['found_and_passes_cuts'] for r in x), 'known.csv'))
    if min(r['V'] for r in X) < 17.5: print('   brighter than 17.5:', m, sum(r['V'] < 17.5 for r in X), 'not in the 0.25 and 0.5 bins', [(r['name'], r['V'], r['found']) for r in X if r['V'] < 17.5])
vr = []
for f in ls('origin/lead', 'results/gates'):
    q = re.search(r'injection_s0*(\d+)_(\d)_(\d)_(fast|slow|backward)', f); t = git('show', 'origin/lead:' + f); fld = f'S{q[1]} {q[2]}-{q[3]}'; rng = 'fast' if q[4] != 'slow' else 'slow'; kind = 'planted, backward orbits' if q[4] == 'backward' else 'planted'
    n0 = int(re.search(r'(\d+) injections', t)[1])
    for l in t.splitlines():
        w = re.match(r'(\d\d\.\d\d) (\d\d\.\d\d)\s+(\d+)\s+([\d.]+) \|\s+(\d+) ([\d.]+) \| ([\d.]+)', l)
        if w:
            n = int(w[3]); k = round(float(w[4]) * n); assert abs(k / n - float(w[4])) < .0051; cp.append(crow(kind, fld, rng, float(w[1]), float(w[2]), n, k, k, 'lead:' + f, 'found = printed fraction (2 decimals) times n'))
        w = re.match(r'V50 .*?all \(([\d.]+), ([\d.]+)\)', l)
        if w: vr.append(dict(kind=kind, field=fld, range=rng, speed_lo='all', speed_hi='all', n=n0, V50=w[1], ceiling=w[2], source='lead:' + f, note=''))
        w = re.match(r'\s+([\d.]+) to ([\d.]+) px/day: n (\d+), V50 ([\d.]+), ceiling ([\d.]+)', l)
        if w: vr.append(dict(kind=kind, field=fld, range=rng, speed_lo=w[1], speed_hi=w[2], n=w[3], V50=w[4], ceiling=w[5], source='lead:' + f, note=''))
for f in ('test_s0042_1_2', 'test_s0043_1_3', 'test_s0070_1_3'):
    j = json.loads(git('show', f'origin/survey-p:survey-p/{f}.json')); fld = f"S{j['sector']} {j['cam']}-{j['ccd']}"; src = f'survey-p:survey-p/{f}.json'
    for key, rng in [(k, m) for k in j for m in ('fast', 'slow') if re.fullmatch(rf'planted[ _]?{m}', k)]:
        P = j[key]
        for a, b, n, k, *_ in P['table']: cp.append(crow('planted, survey-p', fld, rng, a, b, n, k, k, src))
        vr.append(dict(kind='planted, survey-p', field=fld, range=rng, speed_lo='all', speed_hi='all', n=P['n'], V50=P['V50_all'][0], ceiling=P['V50_all'][1], source=src, note=''))
        for a, b, n, v, c in P['by_rate']: vr.append(dict(kind='planted, survey-p', field=fld, range=rng, speed_lo=a, speed_hi=b, n=n, V50=v, ceiling=c, source=src, note=''))
write('completeness.csv', cp); print('   planted tables', collections.Counter((r['kind'], r['field'], r['range']) for r in cp if r['kind'].startswith('planted')), {(r['field'], r['range'], r['kind']): sum(x['n'] for x in cp if (x['field'], x['range'], x['kind']) == (r['field'], r['range'], r['kind'])) for r in cp if r['kind'].startswith('planted')})


def fit(v, h):          # same form as main:assistant/papers-check/scripts/known.py: logistic with a free ceiling, V where half of ALL are found
    def L(p):
        c = 1 / (1 + np.exp(-p[2])); q = np.clip(c / (1 + np.exp(np.clip((v - p[0]) / np.exp(p[1]), -500, 500))), 1e-9, 1 - 1e-9); return -(h * np.log(q) + (1 - h) * np.log(1 - q)).sum()
    b = min((minimize(L, [a, -1.2, 2.5], method='Nelder-Mead', options=dict(maxiter=4000)) for a in (21.5, 22, 22.5)), key=lambda r: r.fun); c = 1 / (1 + np.exp(-b.x[2])); return b.x[0] + np.exp(b.x[1]) * np.log(max(2 * c - 1, 1e-9)), c
rg = np.random.default_rng(1)
for m, lo, hi in (('fast', 0, 99), ('slow', 0, 99)):
    X = [r for r in kn if r['range'] == m and lo <= r['speed_px_day'] < hi]; v = np.array([r['V'] for r in X]); h = np.array([r['found'] for r in X], float); V, c = fit(v, h); B = [fit(v[i], h[i])[0] for i in (rg.integers(0, len(v), len(v)) for _ in range(100))]
    vr.append(dict(kind='known objects, fitted here', field='130 survey fields', range=m, speed_lo='all' if hi == 99 and not lo else lo, speed_hi='all' if hi == 99 and not lo else hi if hi < 99 else 6.4, n=len(X), V50=round(V, 2), ceiling=round(c, 2), source='known.csv; logistic with a free ceiling, as main:assistant/papers-check/scripts/known.py', note=f'+- {np.nanstd(B):.2f} from 100 resamplings; catalogue V')); print('   known V50', m, lo, hi, len(X), round(V, 3), '+-', round(float(np.nanstd(B)), 3), 'ceiling', round(c, 3))
write('completeness_v50.csv', vr)

# ------------------------------------------------------------------ counts.csv
sp = lambda h: math.hypot(h['vx'], h['vy']); ct = []
for lab, m, a, b in (('slow', 'slow', 0, 99), ('fast, under 14 px/day', 'fast', 0, 14), ('fast, 14 px/day and more', 'fast', 14, 99)):
    P = {n: [h for q in S if q['key'][3] == m for h in q['r']['peaks'][n] if h['good'] and a <= sp(h) < b] for n in ('fwd', 'rev')}
    for i in range(23):
        t = 6.5 + i / 4; f = [h for h in P['fwd'] if h['z'] >= t]; r = [h for h in P['rev'] if h['z'] >= t]; k = sum(bool(h.get('known')) for h in f)
        ct.append(dict(range=lab, z_min=t, forward=len(f), forward_known=k, forward_not_matched=len(f) - k, reversed=len(r)))
write('counts.csv', ct); print('   ', [tuple(r.values()) for r in ct if r['z_min'] == 7.5], 'highest reversed z', {m: round(max(h['z'] for q in S if q['key'][3] == m for h in q['r']['peaks']['rev'] if h['good']), 2) for m in ('fast', 'slow')})
print('images used: survey', sum(r['images_used'] for r in out if r['set'] == 'survey'), 'report count (157 fields)', sum(r['images_used'] for r in out if r['in_report_count'] == 'yes'), 'survey-p', sum(r['images_used'] for r in out if r['set'] == 'survey-p'), 'all rows but S63 1-2', sum(r['images_used'] for r in out if r['images_used'] != 'not in the files'))
X = [q for q in S if q['key'][:3] not in ((46, 1, 4), (48, 1, 2))]; print('z 7.5 without S46 1-4 and S48 1-2:', [(lab, *[sum(h['good'] and h['z'] >= 7.5 and a <= sp(h) < b and (n != 'known' or bool(h.get('known'))) for q in X if q['key'][3] == m for h in q['r']['peaks']['rev' if n == 'rev' else 'fwd']) for n in ('fwd', 'known', 'rev')]) for lab, m, a, b in (('slow', 'slow', 0, 99), ('fast <14', 'fast', 0, 14), ('fast >=14', 'fast', 14, 99))])
print('sectors in the 130 survey fields:', sorted(collections.Counter(r['sector'] for r in out if r['set'] == 'survey').items()), 'up to 26:', sum(r['sector'] <= 26 for r in out if r['set'] == 'survey'), 'from 27:', sum(r['sector'] > 26 for r in out if r['set'] == 'survey'))
