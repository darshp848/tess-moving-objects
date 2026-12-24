"""File check: every line of assistant/report/mpc-final/*.psv against the .json of the session that measured it, and against image headers where a second record exists.
  python check_files.py FOLDER_WITH_mpc-1_mpc-2_mpc-3 OUT.json"""
import sys, json, re, datetime as D
from pathlib import Path
B = Path(sys.argv[1]); HERE = Path(__file__).resolve().parents[2] / 'assistant/report/mpc-final'
SRC = {'02': 'mpc-1', '13': 'mpc-1', '14': 'mpc-1', '05': 'mpc-2', '11': 'mpc-2', '24': 'mpc-2', '19': 'mpc-3', '27': 'mpc-3', '32': 'mpc-3'}
T = lambda s: D.datetime.fromisoformat(s.rstrip('Z')[:26]); OUT = {}


def starts(k, b):
    """header start of an exposure as kept by the first or the second code: {image key: (start, exposure, where from)}"""
    S = {}
    def put(img, st, ex, w): S.setdefault(img, []).append((st, ex, w))
    def walk(o, w):
        if isinstance(o, list): [walk(x, w) for x in o]
        elif isinstance(o, dict):
            im = o.get('image'); ex = o.get('exptime_s') or o.get('exptime') or (o.get('time_check') or {}).get('exptime') if isinstance(o.get('time_check') or {}, dict) else o.get('exptime')
            q = dict(o); [q.update(o[n]) for n in ('time_check', 'extra', 'measurement') if isinstance(o.get(n), dict)]
            st = q.get('start_utc') or q.get('dateobs_start') or q.get('date_obs')
            if im and st and (ex or q.get('exptime')): put(im, st, float(ex or q['exptime']), w)
            for v in o.values():
                if isinstance(v, (list, dict)): walk(v, w)
    for f in sorted((B / b / 'mpc').rglob('*.json')):
        if re.search(rf'A{int(k)}(?!\d)', f.name) or f.name == 'results.json' and k == '05': walk(json.load(open(f)), str(f.relative_to(B)))
    return S


def astra():
    """rows 'image W84 date time ra dec sra, sdec' in the GPT reports: {image: (time, ra, dec, sra, sdec)}; the times there are the archive's own dateobs_center for DECam"""
    R = {}; n = lambda x: float(x.replace('\u2212', '-').replace('+', ''))
    for f in sorted((HERE.parents[1] / 'reviews-by-gpt').glob('cloud-mpc-a*.md')):
        for m in re.finditer(r'(c4d_\d{6}_\d{6})\S*[ \t]+(?:\S+[ \t]+)?(\d{4}-\d\d-\d\d)[T ](\d\d:\d\d:[\d.]+)Z?[ \t]+([\d.]+)[ \t]+([+\u2212-]?[\d.]+)[ \t]+([\d.]+)[,/]?[ \t]*([\d.]+)', f.read_text()): R.setdefault(m[1], []).append((T(m[2] + 'T' + m[3]), n(m[4]), n(m[5]), n(m[6]), n(m[7]), f.name))
    return R


AST = astra(); META = {x['archive_filename'].split('/')[-1][:17]: (int(k), x) for k, v in json.load(open(HERE.parents[1] / 'reviews-by-gpt/a32_meta.json')).items() for x in v[:1]}
key = lambda s: set(re.findall(r'\d{4,}', s))
for k, b in SRC.items():
    J = json.load(open(B / b / 'mpc' / f'A{int(k)}.json'))['positions']; E = []; h = None; block = None; L = []; head = []; S = starts(k, b); two = []
    if k == '32':                                               # eight later images: record = first GPT session, as READY says; time and exposure = archive list
        for im, (n, x) in META.items(): a = next(a for a in AST[im] if a[5] == 'cloud-mpc-a19-a27-a32.md'); J.append(dict(image=im, stn='W84', utc_mid=a[0].isoformat(timespec='milliseconds'), ra_deg=a[1], dec_deg=a[2], rms_ra=a[3], rms_dec=a[4], mag=None, mag_err=None, band=None, exptime_s=x['exposure'], expnum=n))
    for l in open(HERE / f'TMOA{k}.psv'):
        l = l.rstrip('\n')
        if l.startswith('! mpcCode'): block = l.split()[2]; head.append(dict(stn=block, lines=[]))
        elif l.startswith('! line'): head[-1]['lines'].append(l[7:])
        elif l.startswith('permID'): h = l.split('|')
        elif l and l[0] not in '#!':
            c = l.split('|'); 
            if len(c) != len(h): E.append(f'columns {l[:60]}')
            q = dict(zip(h, c)); q['block'] = block; L.append(q)
    used = set(); n_start = 0; worst = 0.; kinds = set(); no = []
    for q in L:
        m = [j for j in J if abs((T(j['utc_mid']) - T(q['obsTime'])).total_seconds()) < .0021 and (j['stn'] == q['stn'] or (j['stn'], q['stn']) == ('695', 'U90'))]; w = q['obsSubID']
        if len(m) != 1: E.append(f'{w}: {len(m)} records with this time and station'); continue
        j = m[0]; i = J.index(j)
        if i in used: E.append(f'{w}: record used twice')
        used.add(i)
        for a, bb, tol in (('ra', 'ra_deg', 5.1e-8), ('dec', 'dec_deg', 5.1e-8), ('rmsRA', 'rms_ra', 5.1e-4), ('rmsDec', 'rms_dec', 5.1e-4)):
            if abs(float(q[a]) - j[bb]) > tol: E.append(f'{w}: {a} {q[a]} but {j[bb]}')
        if (q['mag'] == '') != (j['mag'] is None): E.append(f"{w}: magnitude {q['mag'] or 'empty'} but record {j['mag']}, band {j['band']}")
        elif q['mag'] and (abs(float(q['mag']) - j['mag']) > .0051 or abs(float(q['rmsMag']) - j['mag_err']) > .0051 or q['band'].replace('P', '') != str(j['band']).replace('P', '')): E.append(f"{w}: magnitude {q['mag']} {q['rmsMag']} {q['band']} but {j['mag']} {j['mag_err']} {j['band']}")
        if q['exp'] and abs(float(q['exp']) - j['exptime_s']) > .51: E.append(f"{w}: exposure {q['exp']} but {j['exptime_s']}")
        if q['block'] != q['stn']: E.append(f'{w}: station {q["stn"]} in block {q["block"]}')
        if T(q['obsTime']) > D.datetime(2026, 12, 24): E.append(f'{w}: date in the future')
        if not str(j['expnum']) in q['remarks'] and not key(str(j['expnum'])) & key(q['remarks'] + w): E.append(f"{w}: exposure number {j['expnum']} not in the remark")
        if not key(w) & key(j['image'] + ' ' + str(j['expnum'])): E.append(f"{w}: name differs from {j['image']}")
        c = META.get(w) if k == '32' else None
        if c and abs((T(c[1]['dateobs_center']) - T(q['obsTime'])).total_seconds()) > .0021: E.append(f'{w}: not the middle of the archive list')
        two += [abs((a[0] - T(q['obsTime'])).total_seconds()) for a in AST.get(w[:17], [])]
        v = S.get(j['image'], [])
        if v:
            n_start += 1
            for st, ex, wh in v:
                d = (T(st) - T(q['obsTime'])).total_seconds() + ex / 2; kinds.add(wh)
                if abs(d) > abs(worst): worst = d
                if abs(d) > .01: E.append(f'NOTE {w}: start + half the exposure differs by {d:+.3f} s ({wh})')
        else: no.append(w)
    t = [(q['stn'], q['obsTime']) for q in L]; ids = [q['obsSubID'] for q in L]
    if len(set(t)) < len(t) or len(set(ids)) < len(ids): E.append('a line twice')
    if any(q['trkSub'] != f'TMOA{k}' for q in L): E.append('wrong trkSub')
    N = {}; [N.setdefault((q['stn'], q['obsTime'][:10]), []).append(q) for q in L]; single = sum(len(v) == 1 for v in N.values())
    for x in head:
        n = {q['obsTime'][:10] for q in L if q['stn'] == x['stn']}; y = sorted(int(z[:4]) for z in n)
        for l in x['lines']:
            m = re.search(r'(\d+) nights?, (\d{4})(?: to (\d{4}))?', l)
            if m and (int(m[1]), int(m[2]), int(m[3] or m[2])) != (len(n), y[0], y[-1]): E.append(f"header {x['stn']}: '{l}' but {len(n)} nights {y[0]} to {y[-1]}")
            m = re.search(r'(\d+) of (\d+) nights have a single', l)
            if m and (int(m[1]), int(m[2])) != (single, len(N)): E.append(f"header {x['stn']}: '{l}' but {single} of {len(N)}")
    OUT['TMOA' + k] = dict(lines=len(L), records=len(J), errors=[e for e in E if not e.startswith('NOTE')], notes=[e for e in E if e.startswith('NOTE')], header_start_found=n_start, largest_time_difference_s=worst, start_from=sorted(kinds), no_start_record=no, lines_with_time_in_GPT_report=len(two), largest_time_difference_to_GPT_report_s=max(two, default=None))
    print(k, len(L), 'errors', OUT['TMOA' + k]['errors'], '| starts', n_start, 'worst %.4f s' % worst, E and [e for e in E if e.startswith('NOTE')][:4], 'no start:', len(no), no[:3], 'GPT times', len(two), max(two, default=None))
json.dump(OUT, open(sys.argv[2], 'w'), indent=1)
