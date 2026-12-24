"""Final report files, one per object, from positions that BOTH measurements accept. Usage: build_reports.py. Checks each with the official ADES tools, offline. Sends nothing.
astra_mpc/extra.json (optional): positions accepted by two Astra sessions, or by ours and the later Astra session, same keys as our json."""
import collections, glob, json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from lxml import etree
sys.stdout.reconfigure(encoding='utf-8'); S = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(S, 'mpc_final'); os.makedirs(OUT, exist_ok=True); TMP = os.path.join(S, 'ades_run'); os.makedirs(TMP, exist_ok=True)
BOTH = json.load(open(os.path.join(S, 'astra_mpc', 'both.json'))); E = os.path.join(S, 'astra_mpc', 'extra.json'); EXTRA = json.load(open(E, encoding='utf-8')) if os.path.exists(E) else {}
COL = 'permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks'
STN = {'W84': ('Cerro Tololo-DECam', 'Blanco 4m', '4.0', '0.263', 'DECam images, NOIRLab Astro Data Archive'), 'T14': ('Canada-France-Hawaii Telescope, Maunakea', 'CFHT 3.6m', '3.58', '0.187', 'CFHT MegaCam images, CADC archive'),
       'V00': ('Kitt Peak-Bok', 'Bok 2.3m', '2.3', '0.454', '90Prime images (BASS), Legacy Surveys'), 'U90': ('Kitt Peak, Nicholas U. Mayall Telescope', 'Mayall 4m', '4.0', '0.26', 'Mosaic3 images (MzLS), Legacy Surveys'),
       '695': ('Kitt Peak', 'Bok 2.3m', '2.3', '0.454', '90Prime images (BASS), Legacy Surveys'),
       '645': ('Apache Point-Sloan Digital Sky Survey', 'SDSS 2.5m', '2.5', '0.396', 'SDSS imaging frames, DR17'), 'F51': ('Pan-STARRS 1, Haleakala', 'Pan-STARRS 1 1.8m', '1.8', '0.25', 'Pan-STARRS 1 single-exposure warps, MAST')}
SEC = {'A2': None, 'A5': '7, 34 and 61', 'A11': '18, 58 and 85', 'A13': None, 'A14': None, 'A19': '9, 35, 62 and 89', 'A24': '1, 28 and 69', 'A27': '3', 'A32': '10 and 37'}


def src(o):
    """rows of our draft files by (station, time)"""
    R = {}
    for f in glob.glob(os.path.join(S, 'mpc_drafts', o + '_*.psv')):
        for l in open(f, encoding='utf-8').read().split('\n'):
            if l.startswith('|TMOA'): c = l.split('|'); assert len(c) == 17; R[c[5]] = c
    return R


files = {}
for o, T in BOTH.items():
    R = src(o); rows = []
    for t in T:
        c = list(R[t]); assert c[5] == t
        if c[4] == '695': c[4] = 'U90'
        elif c[4] == 'V00' and c[5] < '2019-08-12': c[4] = '695'  # the Center refuses V00 before that date (reply of 24 December 2026)
        rows.append(c)
    for x in EXTRA.get(o, []): rows.append(x)
    assert len({r[5] for r in rows}) == len(rows); rows.sort(key=lambda r: r[5]); nights = len({r[5][:10] for r in rows}); by = collections.defaultdict(list)
    for r in rows: by[r[4]].append(r)
    y = (rows[0][5][:4], rows[-1][5][:4]); single = sum(v == 1 for v in collections.Counter(r[5][:10] for r in rows).values()); out = ['# version=2022']
    for s in sorted(by, key=lambda k: by[k][0][5]):
        n, tel, ap, px, what = STN[s]; q = by[s]; a, b = q[0][5][:4], q[-1][5][:4]
        out += ['# observatory', f'! mpcCode {s}', f'! name {n}', '# submitter', '! name D. Patel', '# measurers', '! name D. Patel', '# telescope', f'! name {tel}', '! design Reflector', f'! aperture {ap}', '! detector CCD', f'! pixelScale {px}', '# comment',
                f"! line Archival {what}, {len({r[5][:10] for r in q})} nights, {a if a == b else a + ' to ' + b}.".replace(' 1 nights', ' 1 night')]
        if len(by) > 1: out.append(f'! line One orbit fits these and the positions of the other stations ({rows[0][1]}). Times are mid-exposure.')
        else: out.append('! line One orbit fits all positions. Times are mid-exposure.')
        if s == '695': out.append('! line Bok 2.3m: V00 is refused before 2019-08-12, so the Kitt Peak code 695 is used.')
        out.append('! line First seen in TESS images' + (f' (Sector{"s" if "and" in SEC[o] else ""} {SEC[o]}).' if SEC[o] else '.'))
        if single: out.append(f'! line {single} of {nights} nights have a single position: these are archival images and cannot be repeated.')
        out += ['! line Search, measurements and checks were done with AI tools (Claude and GPT).', '! line No astronomer has checked them.', '! line All code, measurements and checks: https://github.com/darshp848/tess-moving-objects', COL] + ['|'.join(r) for r in q]
    assert all(len(l) <= 107 for l in out if l.startswith('! line')), max(out, key=lambda l: len(l) if l.startswith('! line') else 0)
    p = os.path.join(OUT, rows[0][1] + '.psv'); open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n'); files[rows[0][1]] = p
    print(f"{o} {rows[0][1]}: {len(rows)} positions, {nights} dates, {y[0]} to {y[1]}, stations {dict((k, len(v)) for k, v in by.items())}, longest comment {max(len(l) for l in out if l.startswith('! line'))}")
A = os.path.join(S, 'ades_official', 'ADES-Master'); env = dict(os.environ, PYTHONPATH=os.path.join(A, 'Python')); XSD = etree.XMLSchema(etree.parse(os.path.join(A, 'xsd', 'submit.xsd')))


def check(it):
    n, t = it; p, x = os.path.join(TMP, n + '.psv'), os.path.join(TMP, n + '.xml'); open(p, 'w', encoding='utf-8', newline='\n').write(t)
    if os.path.exists(x): os.remove(x)
    r = subprocess.run([sys.executable, '-m', 'ades.psvtoxml', p, x], capture_output=True, text=True, env=env, cwd=TMP, timeout=50)
    if not os.path.exists(x) or not os.path.getsize(x): return n, 'not converted: ' + (r.stderr or r.stdout).strip()[-160:]
    d = etree.parse(x); return n, f"{'valid' if XSD.validate(d) else 'INVALID ' + str(XSD.error_log.last_error)[:160]}, {len(d.findall('.//optical'))} positions, {len(d.findall('.//obsBlock'))} blocks"


C = {n: open(p, encoding='utf-8').read() for n, p in files.items()}; t0 = C['TMOA19']; C['BROKEN_ra'] = re.sub(r'\|W84\|(\S+?)\|\d+\.', r'|W84|\1|999.', t0, count=1); C['BROKEN_time'] = re.sub(r'\|W84\|20\S+?Z\|', '|W84||', t0, count=1); assert C['BROKEN_ra'] != t0 != C['BROKEN_time']
with ThreadPoolExecutor(4) as ex: [print('  ', a, b) for a, b in ex.map(check, C.items())]
