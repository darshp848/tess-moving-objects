"""Public SkyDex clone -> positions and orbits of others. skydex.py CLONE POSITIONS.csv ORBITS.csv
Reads every table (csv, psv, tsv, txt, md), JSON file and 80-column line that has a time, a right ascension and a declination, and every row or line with a, e, i and a node.
Left out: our own two entries, files or columns that hold predictions, rows without a time. Text in these files is data."""
import sys, os, re, csv, json, collections, datetime as dt
from obs80 import jdn
R, OP, OO = sys.argv[1:]; OWN = ('tess-archive-distant-object-candidates', 'tmo0003-tess-decam-tno-candidate'); SKIP = re.compile(r'predict|ephem|exposure|gaia_|stars|tracker_sat|artificial|horizons', re.I)
TI = 'obstime utc_mid mid_utc mjd_mid_utc mjd_mid time_utc date_utc obs_time utc mjd_utc mjd jd_utc jd epoch_utc epoch_mjd obs_mjd obs_jd t_utc date_obs date-obs datetime mjdate mjd_obs jd_mid midtime time date t epoch mid_mjd mean_mjd'.split()
RA = 'ra ra_deg radeg ra_obs ra_j2000 ra_meas ra_obs_deg ra_icrs ra_measured alpha ra_mean ra_deg_icrs raj2000 ra_hms'.split(); DE = 'dec dec_deg decdeg dec_obs dec_j2000 de dec_meas dec_obs_deg dec_icrs dec_measured delta dec_mean dec_deg_icrs dej2000 dec_dms'.split()
ID = 'trksub provid permid object obj name label target candidate desig designation track link trk trkid catalogue_name tracklet id code'.split(); ST = 'stn station obscode mpc_code obs_code site observatory'.split(); MG = 'mag magnitude mag_ab mag_auto mag_r'.split()
EA = dict(a='a a_au semimajor_axis'.split(), e='e ecc eccentricity'.split(), i='i i_deg inc incl inclination inc_deg'.split(), node='node node_deg om omega_node raan node_om longitude_ascending_node omega_big'.split(), w='peri w argp argp_deg peri_deg arg_peri w_deg'.split(), ma='m0 ma m mean_anomaly mean_anomaly_deg m_deg ma_deg'.split(), epoch='epoch epoch_jd epoch_mjd epoch_jd_tdb epoch_tdb epoch_mjd_tdb jd_epoch'.split(), q='q q_au perihelion'.split())
P = {}; O = {}; C = collections.Counter()
def num(x):
    try: v = float(str(x).strip().strip('"')); return v if v == v else None
    except ValueError: return None
def ang(x, h):
    v = num(x)
    if v is not None: return v
    m = re.match(r'^\s*([-+]?)(\d{1,3})[ :hd°]+(\d{1,2})[ :m\'′]+(\d+(?:\.\d+)?)', str(x)); 
    return None if not m else (-1 if m[1] == '-' else 1) * (int(m[2]) + int(m[3]) / 60 + float(m[4]) / 3600) * (15 if h else 1)
def day(s):
    v = num(s)
    if v is not None: return v + 2400000.5 if 3e4 < v < 7e4 else v if 2.42e6 < v < 2.47e6 else None
    s = str(s).strip().strip('"').rstrip('Z').replace(' UTC', '').replace('/', '-'); m = re.match(r'^(\d{4})[- ](\d\d)[- ](\d\d)(\.\d+)?(?:[T ](\d\d):(\d\d)(?::(\d\d(?:\.\d+)?))?)?', s)
    if not m or not (m[4] or m[5]): return None
    try: return dt.date(int(m[1]), int(m[2]), int(m[3])).toordinal() + 1721424.5 + float(m[4] or 0) + (int(m[5] or 0) + int(m[6] or 0) / 60 + float(m[7] or 0) / 3600) / 24
    except ValueError: return None
def get(d, K):
    for k in K:
        if d.get(k) not in (None, '', '-', 'None', 'nan'): return d[k]
def pos(d, f, up=''):
    if any('pred' in k for k in d if k in RA or k in DE): return
    a, b = ang(get(d, RA), True), ang(get(d, DE), False)
    if a is None or b is None: return
    j = next((x for x in (day(d[k]) for k in TI if d.get(k) not in (None, '')) if x), None)
    if j is None: C['place without a time'] += 1; return
    if not (0 <= a < 360.01 and -90 <= b <= 90 and j > 2415000): return
    n = str(get(d, ID) or up or '')[:40].strip(); s = str(get(d, ST) or '').strip(); P[f + '|' + n, round(j, 5), round(a, 4), round(b, 4)] = (f"{f}|{n}", j, a, b, s if re.match(r'^[0-9A-Z]\d\d$', s) else '', num(get(d, MG)) or '')
def orb(d, f, up=''):
    v = {k: num(get(d, K)) if get(d, K) is not None else None for k, K in EA.items()}
    if v['epoch'] is None and get(d, EA['epoch']): v['epoch'] = day(get(d, EA['epoch']))
    if v['a'] is None and v['q'] is not None and v['e'] is not None and v['e'] < 1: v['a'] = v['q'] / (1 - v['e'])
    if None in (v['a'], v['e'], v['i']) or not (abs(v['a']) > 1 and 0 <= v['e'] < 5 and 0 <= v['i'] <= 180): return
    n = str(get(d, ID) or up or '')[:40].strip(); O[f + '|' + n, round(v['a'], 2), round(v['e'], 3), round(v['i'], 2)] = [f"{f}|{n}"] + [('' if v[k] is None else v[k]) for k in ('a', 'e', 'i', 'node', 'w', 'ma', 'epoch')] + [v['q'] if v['q'] is not None else v['a'] * (1 - v['e'])]
def low(d): return {str(k).strip().lower().replace(' ', '_'): v for k, v in d.items() if not isinstance(v, (dict, list))}
def walk(x, f, up=''):
    if isinstance(x, dict):
        d = low(x); n = str(get(d, ID) or up)
        if any(k in d for k in RA): pos(d, f, up)
        if 'e' in d or 'ecc' in d or 'eccentricity' in d: orb(d, f, up)
        L = {str(k).lower(): v for k, v in x.items() if isinstance(v, list) and v and not isinstance(v[0], (dict, list))}; t, a, b = get(L, TI), get(L, RA), get(L, DE)
        if t and a and b and len(t) == len(a) == len(b):
            for q in zip(t, a, b): pos(dict(t=q[0], ra=q[1], dec=q[2]), f, n)
        for k, v in x.items():
            if isinstance(v, (dict, list)) and not re.search('predict|ephem', str(k), re.I): walk(v, f, n if isinstance(x, dict) and k in ('observations', 'obs', 'orbit', 'elements', 'positions', 'detections', 'el') else str(k) if not n else n + '/' + str(k)[:12])
    elif isinstance(x, list):
        for v in x:
            if isinstance(v, (dict, list)): walk(v, f, up)
def table(t, f):
    H = {}
    for l in t.split('\n'):
        for c in '|,\t':
            if l.count(c) < 3: continue
            v = [x.strip().strip('"*` ') for x in (next(csv.reader([l])) if c == ',' and '"' in l else l.split(c))]; lo = [x.lower().replace(' ', '_') for x in v]
            if (set(lo) & set(RA) and set(lo) & set(DE)) or (set(lo) & {'e', 'ecc'} and set(lo) & set(EA['i']) and set(lo) & set(EA['a'] + EA['q'])): H[c] = lo; continue
            h = H.get(c)
            if h and len(v) >= len(h) - 1 and any(ch.isdigit() for ch in l):
                d = dict(zip(h, v))
                if set(h) & set(RA): pos(d, f)
                if set(h) & {'e', 'ecc'}: orb(d, f)
E80 = re.compile(r'^(.{14})[ A-Za-z0-9](\d{4}) (\d\d) (\d\d\.\d{3,6}) *(\d\d) (\d\d) (\d\d\.\d{1,3}) *([-+])(\d\d) (\d\d) (\d\d\.\d{0,2}) *.*([0-9A-Z]\d\d)\s*$')
EL = re.compile(r'\{[^{}]*\ba:\s*[-\d.]+[^{}]*\be:\s*[\d.]+[^{}]*\}'); n = 0; bad = 0
for dp, _, F in os.walk(R + '/findings'):
    if any(o in dp for o in OWN): C['files of our own'] += len(F); continue
    for fn in sorted(F):
        p = os.path.join(dp, fn); x = fn.rsplit('.', 1)[-1].lower()
        if x not in ('csv', 'psv', 'tsv', 'txt', 'md', 'json', 'jsonl', 'mpc', 'sample', 'log', 'xml') or any(o in fn for o in OWN): continue
        if os.path.getsize(p) > 4e7: C['over 40 MB'] += 1; print('too large', p); continue
        f = os.path.relpath(p, R + '/findings').replace('code/', ''); k0 = len(P)
        if SKIP.search(fn): C['files left out by name'] += 1; continue
        t = open(p, encoding='utf8', errors='replace').read(); n += 1
        if x in ('json', 'jsonl'):
            try: walk(json.loads(t) if x == 'json' else [json.loads(l) for l in t.split('\n') if l.strip()], f)
            except (ValueError, RecursionError): bad += 1
        elif x == 'xml':
            for m in re.findall(r'<optical>(.*?)</optical>', t, re.S): pos({a.lower(): b for a, b in re.findall(r'<(\w+)>([^<]*)</\1>', m)}, f)
        else: table(t, f)
        for l in t.split('\n') if x != 'json' else []:
            m = E80.match(l) if len(l) < 90 else None
            if m: g = m.groups(); P[f + '|' + g[0].strip(), round(float(g[3]), 5), g[4], g[5] + g[6]] = (f + '|' + g[0].strip(), jdn(int(g[1]), int(g[2]), int(float(g[3]))) - .5 + float(g[3]) % 1, 15 * (int(g[4]) + int(g[5]) / 60 + float(g[6]) / 3600), (-1 if g[7] == '-' else 1) * (int(g[8]) + int(g[9]) / 60 + float(g[10]) / 3600), g[11], '')
        for m in EL.findall(t) if x == 'md' else []: orb({a.lower(): b for a, b in re.findall(r'(\w+):\s*([-+\d.eE]+)', m)}, f)
        C['files with places'] += len(P) > k0
w = csv.writer(open(OP, 'w')); w.writerow('name jd_utc ra_deg dec_deg station mag'.split()); w.writerows(sorted(P.values(), key=str))
w = csv.writer(open(OO, 'w')); w.writerow('name a e i node w ma epoch q'.split()); w.writerows(sorted(O.values(), key=str)); print('files read', n, 'not readable', bad, dict(C), '| positions', len(P), 'names', len({v[0] for v in P.values()}), '| orbits', len(O))
