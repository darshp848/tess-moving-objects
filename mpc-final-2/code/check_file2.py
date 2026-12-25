"""File check of one report file: format, stations, errors, no position twice, every line against the records of the sessions that measured it, and times.
  python check_file2.py FILE.psv OUT.json CADC.csv SECOND.json RECORD.json [RECORD.json ...]
CADC.csv: start and end (MJD, UTC) from the Canadian archive's own table. SECOND.json: the list of the other system (errors: the larger of two is written).
Pan-STARRS warps (F51): the number at the end of the warp name is the start in UTC (MJD); the header is in TAI. File and record must be in UTC."""
import os, sys, json, csv, re, math, datetime as D
f, out, cadc, sec = sys.argv[1:5]; T = lambda s: D.datetime.fromisoformat(s.rstrip('Z')[:26]); E = []; N = []; L = []; block = None; com = {}
COL = 'permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks'
nm = re.search(r'TMOA(\d+)', f)[1]; ob = 'A' + str(int(nm))
for n, l in enumerate(open(f, encoding='utf-8')):
    l = l.rstrip('\n')
    if not l.isascii(): E.append(f'line {n+1}: not plain ASCII')
    if n == 0 and l != '# version=2022': E.append('first line is not the ADES version')
    if l.startswith('! mpcCode'): block = l.split()[2]; com[block] = []
    elif l.startswith('! line'):
        com[block].append(l[7:])
        if len(l) > 87: N.append(f'comment line longer than 80 characters: {l[:40]}')
    elif l.startswith('permID'):
        if l != COL: E.append(f'line {n+1}: unexpected column names')
    elif l and l[0] not in '#!':
        c = l.split('|')
        if len(c) != 17: E.append(f'line {n+1}: {len(c)} columns')
        q = dict(zip(COL.split('|'), c)); q['block'] = block; L.append(q)
    elif not l: N.append(f'empty line {n+1}')
J = []
for p in sys.argv[5:]:
    d = json.load(open(p)); d = d.get('objects', d); d = d.get(ob, d); J += [j for j in (d['positions'] if isinstance(d, dict) else d) if j.get('object', ob) == ob]
MAG = [j for p in os.environ.get('MAGS', '').split() for d in [json.load(open(p))] for j in d.get('objects', d).get(ob, {}).get('positions', [])]     # MAGS: records of link-1, which measured the CFHT magnitudes
C = {}
for r in csv.DictReader(open(cadc)): C.setdefault((r['observationID'], round(float(r['time_exposure'] or 0))), []).append(r)
A = [a for a in json.load(open(sec)) if a['object'] == ob]; rows = []; used = set()
for q in L:
    w = q['obsSubID']; t = T(q['obsTime']); r = dict(sub=w, stn=q['stn'])
    m = [i for i, j in enumerate(J) if abs((T(j['utc_mid']) - t).total_seconds()) < .0021 and (j['stn'] == q['stn'] or (j['stn'], q['stn']) in (('695', 'U90'), ('V00', '695')))]
    if len(m) != 1: E.append(f'{w}: {len(m)} records with this time and station')
    else:
        j = J[m[0]]; E += [f'{w}: record used twice'] * (m[0] in used); used.add(m[0])
        r['record_minus_file_time_s'] = round((T(j['utc_mid']) - t).total_seconds(), 3)
        for a, b in (('ra', 'ra_deg'), ('dec', 'dec_deg')):
            if abs(float(q[a]) - j[b]) > 5.1e-8: E.append(f'{w}: {a} {q[a]} but record {j[b]}')
        for a, b in (('rmsRA', 'rms_ra'), ('rmsDec', 'rms_dec')):
            if float(q[a]) < j[b] - 5.1e-4: E.append(f'{w}: {a} {q[a]} smaller than the record {j[b]}')
        if q['mag'] and not any(x.get('mag') and abs(float(q['mag']) - x['mag']) <= .0051 and q['band'][-1] == x['band'][-1] for x in [j] + [m for m in MAG if m['stn'] == q['stn'] and abs((T(m['utc_mid']) - t).total_seconds()) < .01]): E.append(f'{w}: magnitude or band differs')
        if q['exp'] and abs(float(q['exp']) - j['exptime_s']) > .51: E.append(f'{w}: exposure {q["exp"]} but {j["exptime_s"]}')
        r['error_in_file_over_record'] = round(float(q['rmsRA']) / j['rms_ra'], 2)
    num = re.search(r'expnum (\S+)', q['remarks']); num = num and num[1]
    c = [x for k, v in C.items() if k[0] == num and q['stn'] == 'T14' for x in v if abs(k[1] - float(q['exp'])) < 1.5 and x['time_bounds_lower']]
    if c:
        x = c[0]; a = D.datetime(1858, 11, 17) + D.timedelta(days=float(x['time_bounds_lower'])); ex = float(x['time_exposure'])
        r['archive_start_plus_half_exposure_minus_file_s'] = round((a + D.timedelta(seconds=ex / 2) - t).total_seconds(), 3)
        if abs(r['archive_start_plus_half_exposure_minus_file_s']) > 10: E.append(f'{w}: time differs from the archive by over 10 s')
    if q['stn'] == 'F51':
        g = re.search(r'\.(\d{5})_(\d{5})', w); a = D.datetime(1858, 11, 17) + D.timedelta(days=int(g[1]) + int(g[2]) / 1e5); r['name_start_plus_half_exposure_minus_file_s'] = round((a + D.timedelta(seconds=float(q['exp']) / 2) - t).total_seconds(), 2) if g and q['exp'] else None
        if r['name_start_plus_half_exposure_minus_file_s'] is None or abs(r['name_start_plus_half_exposure_minus_file_s']) > 1.5: E.append(f'{w}: not the UTC middle by the start in the name')
    g = re.match(r'(?:wfi|c4d|g96|ksb|k4m)_(\d{6})_(\d{6})', w)
    if g and q['exp'] and q['stn'] != 'G96': r['name_time_plus_half_exposure_minus_file_s'] = round((D.datetime.strptime(g[1] + g[2], '%y%m%d%H%M%S') + D.timedelta(seconds=float(q['exp']) / 2) - t).total_seconds(), 1)
    g = re.match(r'ztf_(\d{8})(\d{6})', w)
    if g: r['name_time_minus_file_s'] = round((D.datetime.strptime(g[1], '%Y%m%d') + D.timedelta(days=int(g[2]) / 1e6) - t).total_seconds(), 1)
    if re.match(r'k4m_\d{6}_\d{6}', w):
        a = D.datetime.strptime(w[4:17], '%y%m%d_%H%M%S'); r['name_start_plus_half_exposure_minus_file_s'] = round((a + D.timedelta(seconds=float(q['exp']) / 2) - t).total_seconds(), 2)
    m = [a for a in A if abs((T(a['utc_mid']) - t).total_seconds()) < 1 and a['station'] == q['stn']]
    if m:
        a = m[0]; de, dn = (float(q['ra']) - a['ra']) * 3600 * math.cos(math.radians(a['dec'])), (float(q['dec']) - a['dec']) * 3600; r['file_minus_other_system_E_N_arcsec'] = [round(de, 3), round(dn, 3)]
        if min(float(q['rmsRA']) - a['sig_e'], float(q['rmsDec']) - a['sig_n']) < -5.1e-4: E.append(f'{w}: error smaller than that of the other system')
    if q['stn'] != q['block']: E.append(f'{w}: station in the wrong block')
    if q['stn'] not in ('T14', 'W84', 'U90', 'F51', '695', '809', 'I41', 'G96'): E.append(f'{w}: unexpected station {q["stn"]}')
    if not 0 < float(q['rmsRA']) < 1 or not 0 < float(q['rmsDec']) < 1: E.append(f'{w}: strange error')
    if q['trkSub'] != 'TMOA' + nm: E.append(f'{w}: wrong trkSub')
    if not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z', q['obsTime']) or t > D.datetime(2026, 12, 25): E.append(f'{w}: strange time')
    if q['mode'] != 'CCD' or q['astCat'] != 'Gaia3' or (q['mag'] and not (q['band'] and q['rmsMag'] and q['photCat'])): E.append(f'{w}: a field is missing or strange')
    r['sn_of_record'] = J[m0].get('sn') if (m0 := next((i for i, j in enumerate(J) if j['stn'] == q['stn'] and abs((T(j['utc_mid']) - t).total_seconds()) < .0021), None)) is not None else None; rows.append(r)
for i, a in enumerate(L):
    for b in L[:i]:
        if a['stn'] == b['stn'] and abs((T(a['obsTime']) - T(b['obsTime'])).total_seconds()) < 5 or a['obsSubID'] == b['obsSubID'] or (a['ra'], a['dec']) == (b['ra'], b['dec']): E.append(f"{a['obsSubID']} and {b['obsSubID']}: the same position twice")
Q = {}; [Q.setdefault((q['stn'], q['obsTime'][:10]), []).append(q) for q in L]; single = sum(len(v) == 1 for v in Q.values())
for st, ls in com.items():
    n = {d for s, d in Q if s == st}; y = sorted(int(z[:4]) for z in n)
    for l in ls:
        m = re.search(r'(\d+) nights?, (\d{4})(?: to (\d{4}))?', l)
        if m and (int(m[1]), int(m[2]), int(m[3] or m[2])) != (len(n), y[0], y[-1]): E.append(f'comment {st}: "{l}" but {len(n)} nights {y[0]} to {y[-1]}')
        m = re.search(r'(\d+) of (\d+) nights have a single', l)
        if m and (int(m[1]), int(m[2])) != (single, len(Q)): E.append(f'comment {st}: "{l}" but {single} of {len(Q)}')
json.dump(dict(object='TMOA' + nm, lines=len(L), nights=len(Q), nights_with_one_position=single, errors=E, notes=N, comments=com, rows=rows), open(out, 'w'), indent=1)
print(len(L), 'lines,', len(Q), 'nights, errors', E, 'notes', N); [print(r) for r in rows]
