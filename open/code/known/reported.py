"""Repaired list builder: every orbit and every place that the public lists hold, no filter on e, a or folder names. reported.py KNOWNDIR
-> reported.json (orbits: name, src, q, e, i, node, peri, and M/Tp/epoch if given) and places.npz (JD UTC, RA, Dec, station, name, file). Prints for every source what is read and what is lost, with the reason."""
import sys, os, re, csv, json, glob, gzip, collections, datetime as dt, numpy as np
D = sys.argv[1]; B = D + '/skydex/findings/'; ORB = []; PL = []; NT = collections.Counter(); LOSS = collections.defaultdict(collections.Counter); csv.field_size_limit(10**9)
SY = dict(a='a a_au a_helio_au a_bary_au semimajor_axis semi_major_axis semimajor_axis_au a_fit'.split(), q='q q_au perihelion_au q_helio_au q_bary_au peri_dist'.split(), e='e ecc eccentricity e_helio e_bary e_fit'.split(), i='i i_deg inc inc_deg incl incl_deg inclination inclination_deg i_helio_deg i_bary_deg'.split(), node='node node_deg om om_deg omega_node raan lan long_node capom ascending_node_deg longnode ascnode node_helio_deg bigomega omega_big_deg asc_node_deg'.split(), peri='peri peri_deg argp argp_deg w w_deg arg_peri arg_per argperi argperi_deg aop omega omega_deg arg_perihelion_deg peri_helio_deg'.split(), M='m0_deg m_deg m0 mean_anomaly_deg m mean_anomaly'.split(), Tp='tp t_peri tp_jd tp_jd_tdb'.split(), epoch='epoch_jd_tdb epoch_jd epoch_mjd_tdb epoch_mjd epoch epoch_jd_tt'.split(), H='h_v h h_r h_mpc h_mag'.split())
NAME = 'id label object name candidate trksub desig designation code target catalogue_name mpc_designation obj'.split()
TI = 'obstime utc_mid mid_utc mjd_mid_utc mjd_mid time_utc date_utc obs_time utc mjd_utc mjd jd_utc jd epoch_utc mjd_obs t_mjd date_obs jd_mid time mid_mjd obs_mjd utc_iso isot dateobs obsdate epoch_mjd epoch_jd'.split(); RA = 'ra ra_deg radeg ra_obs ra_j2000 ra_meas ra_obs_deg ra_icrs ra_observed alpha ra_measured_deg ra_fit obs_ra ra_o raj2000'.split(); DE = 'dec dec_deg decdeg dec_obs dec_j2000 de dec_meas dec_obs_deg dec_icrs dec_observed delta dec_measured_deg dec_fit obs_dec dec_o dej2000 decj2000'.split(); ST = 'stn station obscode mpc_code site obs_code observatory code'.split()
def f(x):
    m = re.match(r'\s*["\']?([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)', str(x)); return float(m[1]) if m else None
def jd(s):
    s = str(s).strip().strip('"\'').rstrip('Z').replace(' ', 'T')
    if re.fullmatch(r'[-+]?\d+\.?\d*', s): q = float(s); return q + 2400000.5 if 4e4 < q < 7e4 else q if 2.44e6 < q < 2.47e6 else None
    try: x = dt.datetime.fromisoformat(s[:26]); return x.toordinal() + 1721424.5 + (x.hour + x.minute / 60 + (x.second + x.microsecond / 1e6) / 3600) / 24
    except ValueError: return None
def orbit(d, src, name):
    g = {}
    for k, n in SY.items():
        for c in n:
            if d.get(c) not in (None, ''):
                v = f(d[c])
                if v is not None: g[k] = v; break
    n = sum(k in g for k in ('e', 'i', 'node', 'peri')) + ('a' in g or 'q' in g)
    if n < 3: return None
    if n < 5: return 'elements missing (' + ','.join(k for k in ('e', 'i', 'node', 'peri') if k not in g) + ('' if 'a' in g or 'q' in g else ',a and q') + ')'
    if not (0 <= g['e'] < 20 and 0 <= abs(g['i']) <= 180): return 'values out of range'
    if 'q' in g and g.get('a', 0) > 0 and g['e'] < .99 and abs(g['q'] / (g['a'] * (1 - g['e'])) - 1) > .05: LOSS['orbits whose q does not agree with a and e (a and e used)'][src[-60:]] += 1; del g['q']
    if 'q' not in g: g['q'] = g['a'] * (1 - g['e']) if g['e'] != 1 else 0
    if g['q'] <= 0: g['q'] = abs(g.get('a', 0)) * abs(1 - g['e'])           # tables that print a without its sign
    if not g['q'] > 0: return 'no size (a and q unusable)'
    ORB.append(dict(name=str(name)[:80], src=src, **{k: g[k] for k in g})); return 'ok'
def cap(k): k = str(k).strip().strip('"*`'); return 'aphelion' if re.match(r'Q($|[_ (])', k) else k      # Q is the aphelion, q the perihelion
def low(r): return {re.sub(r'\s*\(.*?\)|\s*\[.*?\]', '', cap(k)).strip().strip('"*`').lower().replace(' ', '_').replace('-', '_'): v for k, v in r.items() if k is not None}
def walk(o, name, src, C, P):
    if isinstance(o, dict):
        d = low(o); nm = next((str(d[c]) for c in NAME if isinstance(d.get(c), (str, int))), name); r = orbit({k: v for k, v in d.items() if not isinstance(v, (dict, list))}, src, nm)
        if r: C['orbits ' + r] += 1
        t, a, b = [next((d[c] for c in S if isinstance(d.get(c), (int, float, str))), None) for S in (TI, RA, DE)]
        if a is not None and b is not None: place(t, a, b, d.get('stn') or d.get('station') or '', nm, src, P)
        for k, v in o.items(): walk(v, nm if not re.fullmatch(r'[A-Z]{2,5}[\w-]*\d+\w*', str(k)) else str(k), src, C, P)
    elif isinstance(o, list):
        for v in o[:20000]: walk(v, name, src, C, P)
def sex(x, h):
    m = re.fullmatch(r'\s*([-+]?)(\d+)[: hd]\s*(\d+)[: m\']\s*([\d.]+)\D*', str(x)); return None if not m else (-1 if m[1] == '-' else 1) * (int(m[2]) + int(m[3]) / 60 + float(m[4]) / 3600) * (15 if h else 1)
def place(t, a, b, st, nm, src, P):
    j = jd(t) if t is not None else None; x = sex(a, 1); y = sex(b, 0); x = f(a) if x is None else x; y = f(b) if y is None else y
    if j is None: P['places without a time'] += 1; NT[src] += 1; return
    if x is None or y is None or not (-1 <= x <= 361 and abs(y) <= 90): P['places unreadable'] += 1; return
    PL.append((j, x % 360, y, str(st)[:3], str(nm)[:40], src[-110:])); P['places ok'] += 1
def obs80(l, src, P):
    m = re.match(r'^(.{14}).(\d{4}) (\d\d) (\d\d\.\d+)\s*(\d\d) (\d\d) (\d\d\.?\d*)\s*([-+]\d\d) (\d\d) (\d\d\.?\d*)', l)
    if not m or len(l.rstrip()) < 60: return 0
    try: j = dt.date(int(m[2]), int(m[3]), 1).toordinal() + 1721424.5 + float(m[4]) - 1
    except ValueError: return 0
    PL.append((j, 15 * (int(m[5]) + int(m[6]) / 60 + float(m[7]) / 3600), (-1 if m[8][0] == '-' else 1) * (abs(int(m[8])) + int(m[9]) / 60 + float(m[10]) / 3600), l.rstrip()[77:80], m[1].strip()[:40], src[-110:])); P['places ok'] += 1; return 1
files = [(p, p[len(B):]) for p in sorted(glob.glob(B + '**/*', recursive=True)) if os.path.isfile(p)] + [(p, 'OrbitSift/' + os.path.basename(p)) for p in sorted(glob.glob(D + '/gct/x/anc/*.psv'))] + [(D + '/supp/Table_S1_catalogue.csv', 'Giorgi Zenodo 25157200')]
for p, s in files:
    x = os.path.splitext(p)[1][1:].lower() or 'none'; K = 'OrbitSift' if s.startswith('OrbitSift') else 'Giorgi' if s.startswith('Giorgi') else 'SkyDex ' + x; C = LOSS[K]
    if x not in ('csv', 'psv', 'tsv', 'json', 'jsonl', 'md', 'txt', 'mpc', 'mpc80', 'tbl', 'out', 'ecsv', 'xml', 'dat', 'log', 'receipt', 'obs', '80'): LOSS['other files not read (code, pictures)'][x] += 1; continue
    if os.path.getsize(p) > 1.5e8: C['files over 150 MB, skipped'] += 1; continue
    t = open(p, encoding='utf8', errors='replace').read(); C['files'] += 1; dl = '|' if x == 'psv' else '\t' if x == 'tsv' else ','
    if x in ('csv', 'psv', 'tsv'):
        h = None; hit = False
        for v in csv.reader(t.replace('\0', '').split('\n'), delimiter=dl) if x != 'psv' else (l.split('|') for l in t.split('\n')):
            q = list(low({k: 0 for k in v})) if v else []; w = set(q)
            if len(w) > 2 and ((w & set(RA) and w & set(DE)) or (w & set(SY['e']) and w & set(SY['i']))) and not any(re.fullmatch(r'[-+]?\d+\.\d+', z) for z in q): h = [re.sub(r'\s*\(.*?\)|\s*\[.*?\]', '', cap(z)).strip().strip('"*`').lower().replace(' ', '_').replace('-', '_') for z in v]; hit = True; continue
            if h is None or len(v) < 3: continue
            d = dict(zip(h, v)); nm = next((d[c].strip() for c in NAME if d.get(c) and d[c].strip()), '?'); r = orbit(d, s, nm)
            if r: C['orbits ' + r] += 1
            a, b = [next((d[c] for c in S if d.get(c)), None) for S in (RA, DE)]
            if a and b: place(next((d[c] for c in TI if d.get(c)), None), a, b, next((d[c].strip() for c in ST if d.get(c)), ''), nm, s, C)
        if not hit: C['tables without a place or orbit header'] += 1
    elif x in ('json', 'jsonl'):
        try: walk(json.loads(t) if x == 'json' else [json.loads(l) for l in t.split('\n') if l.strip()], os.path.basename(p), s, C, C)
        except (ValueError, RecursionError): C['json unreadable'] += 1
    else:
        k = sum(obs80(l, s, C) for l in t.split('\n'))
        if x == 'md':
            for m in re.finditer(r'\n(\s*)(?:- )?el:\s*\n((?:\1\s+\S.*\n)+)', t):
                r = orbit(low(dict(re.findall(r'([\w ]+):\s*(\S+)', m[2]))), s, os.path.basename(p)[:-3]); C['orbits ' + str(r)] += 1
            w = {k: re.search(z, t, re.I) for k, z in dict(q=r'\bq\s*(?:=|~|≈|of|about)?\s*(\d+\.?\d*)', a=r'\ba\s*(?:=|~|≈|about)?\s*(\d+\.\d+)', e=r'\be\s*(?:=|~|≈|about)?\s*([01]\.\d+)', i=r'\bi\s*(?:=|~|≈|about)?\s*(\d+\.?\d*)', node=r'(?:node|Ω)\s*(?:=|~|≈|about)?\s*(\d+\.?\d*)', peri=r'(?:argument of perihelion|\bperi|ω|argp)\s*(?:=|~|≈|about)?\s*(\d+\.?\d*)').items()}
            if w['i'] and w['node'] and (w['q'] or w['a']) and re.search(r'perihel|comet|centaur|neptun|kuiper|orbit', t[:6000], re.I):
                r = orbit({k: z[1] for k, z in w.items() if z}, s + ' (text)', os.path.basename(p)[:-3]); C['orbits in text ' + str(r)] += 1
for o in json.load(open(D + '/supp.json')):
    if o['src'] == 'JPL only' or 'LITERATURE' in o['src']: ORB.append(dict(name=o['name'], src=o['src'], a=o['a'], q=o['a'] * (1 - o['e']), e=o['e'], i=o['i'], node=o['node'], peri=o['peri']))
for k in sorted(LOSS):
    if LOSS[k]: print(k, dict(LOSS[k]))
print('most places without a time, folders of moving objects:', [z for z in NT.most_common() if re.search(r'tno|comet|kbo|centaur|dso|dtn|tmo|gct|mover|trojan|asteroid|precover|rubin|nsc', z[0], re.I)][:25])
print('orbits with e >= 1:', [(o['name'], o['src'][-60:], o['e'], o['q']) for o in ORB if o['e'] >= 1])
E_ = np.array([o['e'] for o in ORB]); print('orbits', len(ORB), 'with e >= 1:', int((E_ >= 1).sum()), 'names', len({o['name'] for o in ORB})); print('places', len(PL), 'from TESS (C57)', sum(x[3] == 'C57' for x in PL))
for w in ('dso0004', 'DSO0004'): print(w, 'orbits', sum(w in o['name'] or w in o['src'] for o in ORB), 'places', sum(w in x[4] or w in x[5] for x in PL))
json.dump(ORB, open(D + '/reported.json', 'w')); X = list({x: 0 for x in PL}); print('different places', len(X)); np.savez(D + '/places.npz', t=np.array([x[0] for x in X]), ra=np.array([x[1] for x in X]), de=np.array([x[2] for x in X]), st=np.array([x[3] for x in X]), name=np.array([x[4] for x in X]), src=np.array([x[5] for x in X]))
# the catalogue files
n = collections.Counter()
for l in gzip.open(D + '/mpc/MPCORB.DAT.gz', 'rt', encoding='latin1'):
    if len(l) < 160 or l.startswith('-') or not l[20:21].strip(): n['MPCORB header or short lines'] += len(l) > 5; continue
    try: e = float(l[70:79]); a = float(l[92:103]); n['MPCORB ok'] += 1; n['MPCORB e >= 1 (dropped in the joint fits and own-date test before)'] += e >= 1
    except ValueError: n['MPCORB unreadable'] += 1; print('unreadable', l[:110])
J = json.load(open(D + '/jpl/comets.json')); F = J['fields']
for r in J['data']: r = dict(zip(F, r)); n['JPL comets'] += 1; n['JPL comets without a needed element'] += any(r[k] is None for k in ('epoch', 'e', 'q', 'i', 'om', 'w', 'tp')); n['JPL comets with epoch over 60 years from 2021 (left out by build.py)'] += r['epoch'] is not None and abs(float(r['epoch']) - 2459500) >= 60 * 365.25; n['JPL comets with e >= 1 (kept before)'] += r['e'] is not None and float(r['e']) >= 1
print(dict(n))
