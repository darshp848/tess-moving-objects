"""TMOA36.psv (object P4 of survey-p). Both programs: branch p4-1, p4/positions.json, checked here against the raw results p4/first*.json and p4/second/measured*.json.
Rule, the one used for A19, A24, A32 and A35: both programs S/N 5 or more; each passes its own rules; at most 0.15 arcsec per axis and 3 combined errors apart; times within 1 s; no session names a doubt that the source may be something else.
The place of the second program is written, with the larger error. Magnitudes: only r and i of DECam, as the last check measured them against 80 to 100 Pan-STARRS stars each (branch mpc-final-5, mpc-final-5/magnitudes.json, section 8 of its RESULT.md); none for g, Sloan and CFHT. Sends nothing."""
import hashlib, json, math, os, subprocess, sys
from datetime import datetime
from lxml import etree
sys.stdout.reconfigure(encoding='utf-8'); H = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(H); G = os.path.join(S, 'tess-moving-objects'); OUT = os.path.join(S, 'mpc_a36'); os.makedirs(OUT, exist_ok=True)
show = lambda r: json.loads(subprocess.run(['git', '-C', G, 'show', 'origin/p4-1:p4/' + r], capture_output=True, check=True).stdout)
A = show('positions.json')['A36']['positions']; FIRST = {}; SECOND = []
for f in ('first.json', 'first2.json', 'first3.json'): FIRST.update({k: v for k, v in show(f).items() if isinstance(v, dict) and 'ra' in v})
for f in ('measured.json', 'measured2.json', 'measured3.json'): SECOND += show('second/' + f)
DOUBT = {'decam-488158-N1': 'reviewer: long shape, S/N 6 to 7, a Pan-STARRS detection within 0.1 arcsec; the shape limit was read again after the number was seen',
         'sdss-2576-5-52-i': 'reviewer: own detection finds nothing there, S/N 4.3 to 5.0'}
MAG = {'decam-660462-N26': (22.17, .07), 'decam-661964-N27': (22.24, .08), 'decam-669945-S28': (22.22, .09), 'decam-1321786-S11': (22.15, .11)}; J = json.loads(subprocess.run(['git', '-C', G, 'show', 'origin/mpc-final-5:mpc-final-5/magnitudes.json'], capture_output=True, check=True).stdout)
for k, (m, e) in MAG.items(): v = [J[k]['aperture_3px'], J[k]['aperture_4px']]; assert abs(m - (v[0]['mag'] + v[1]['mag']) / 2) < .0051 and e == max(x['err'] for x in v), k
PROG = {'decam-1321786-S11': '2019A-0305'}; rows, table = [], []
for a in A:
    n, why = a['image'], []; c = math.cos(math.radians(a['dec_deg'])); f = FIRST[n]; t = datetime.fromisoformat(a['utc_mid'].rstrip('Z'))
    near = [(math.hypot((s['ra'] - a['ra_deg']) * c, s['dec'] - a['dec_deg']) * 3600, s, m) for m in SECOND if m['name'].startswith(n) for s in m['sources']]
    d0, s, m = min(near, key=lambda q: q[0]); assert d0 < .001, (n, 'place not in the raw result of the second program', d0)
    assert abs(f['ra'] - a['first']['ra']) < 1e-6 and abs(f['dec'] - a['first']['dec']) < 1e-6, n
    de, dn = (s['ra'] - f['ra']) * 3600 * c, (s['dec'] - f['dec']) * 3600; e1, e2 = f['rms'], s['err_total_arcsec']; dt = (datetime.fromisoformat(m['utc_mid'].rstrip('Z')) - datetime(1858, 11, 17)).total_seconds() - f['mjd'] * 86400
    if f['sn'] < 5 or s['sn'] < 5: why.append('S/N under 5 in one program')
    if not s['accepted']: why.append('fails a rule of the second program')
    if max(abs(de), abs(dn)) > .15 or abs(de) > 3 * math.hypot(e1[0], e2[0]) or abs(dn) > 3 * math.hypot(e1[1], e2[1]): why.append('the two places differ by more than allowed')
    if abs(dt) > 1: why.append('times differ')
    if n in DOUBT: why.append(DOUBT[n])
    er = [max(e1[0], e2[0]), max(e1[1], e2[1])]; assert abs(er[0] - a['rms_ra']) < .0011 and abs(er[1] - a['rms_dec']) < .0011, (n, er, a['rms_ra'], a['rms_dec'])
    table.append(f"| {n} | {t:%Y-%m-%d %H:%M:%S} | {a['stn']} | {a['band']} | {f['sn']:.1f}, {s['sn']:.1f} | {de:+.3f}, {dn:+.3f} | {'**out:** ' + '; '.join(why) if why else 'in'} |"); print(table[-1], f'dt {dt:+.2f}')
    if why: continue
    q = a['stn'] == 'W84' and a['band'] in 'ri'; pr = PROG.get(n) or a['program']; ex = n.split('-')[1]
    rem = {'W84': f'{pr} expnum {ex}', 'T14': f'{pr} CFH12K {ex}', '645': f"SDSS run {ex}"}[a['stn']]
    rows.append([a['stn'], ['', 'TMOA36', n, 'CCD', a['stn'], t.strftime('%Y-%m-%dT%H:%M:%S.') + f'{t.microsecond // 1000:03d}Z', f"{s['ra']:.7f}", f"{s['dec']:+.7f}", f'{er[0]:.3f}', f'{er[1]:.3f}', 'Gaia3',
                 f'{MAG[n][0]:.2f}' if q else '', f'{MAG[n][1]:.2f}' if q else '', {'r': 'Pr', 'i': 'Pi'}[a['band']] if q else '', 'PS1_DR2' if q else '', f"{a['exptime_s']:.0f}", rem]])
rows.sort(key=lambda r: r[1][5]); allr = [r[1] for r in rows]; N = sorted({c[5][:10] for c in allr}); one = sum(sum(d[5][:10] == n for d in allr) == 1 for n in N)
TEL = {'645': ('Apache Point-Sloan Digital Sky Survey', 'SDSS 2.5m', '2.5', '0.396'), 'T14': ('Canada-France-Hawaii Telescope, Maunakea', 'CFHT 3.6m', '3.6', '0.206'), 'W84': ('Cerro Tololo-DECam', 'Blanco 4m', '4.0', '0.263')}
NOTE = [f'Archival images of SDSS, CFHT and DECam, {len(N)} nights, {N[0][:4]} to {N[-1][:4]}.', 'One orbit fits all positions. Times are mid-exposure (SDSS: good to about 5 s).', 'We found it from a signal in TESS images (Sector 83).',
        'Other teams searched the DECaLS images (2014B-0404) for distant objects;', 'they may already have this object. We found no published record of it.', f'{one} of {len(N)} nights have a single position: these are archival images.',
        'Search, measurements and checks were done with AI tools (Claude and GPT).', 'No astronomer has checked them.', 'All data and code: https://github.com/darshp848/tess-moving-objects']
L = ['# version=2022']
for stn in ('645', 'T14', 'W84'):
    k = [r[1] for r in rows if r[0] == stn]; w = TEL[stn]
    if not k: continue
    L += ['# observatory', f'! mpcCode {stn}', f'! name {w[0]}', '# submitter', '! name D. Patel', '# measurers', '! name D. Patel', '# telescope', f'! name {w[1]}', '! design Reflector', f'! aperture {w[2]}', '! detector CCD', f'! pixelScale {w[3]}', '# comment'] + [f'! line {n}' for n in NOTE]
    L += ['permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks'] + ['|'.join(c) for c in k]
x = '\n'.join(L) + '\n'; open(os.path.join(OUT, 'TMOA36.psv'), 'w', encoding='utf-8', newline='\n').write(x); open(os.path.join(OUT, 'table.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(table) + '\n')
X = os.path.join(S, 'ades_official', 'ADES-Master'); env = dict(os.environ, PYTHONPATH=os.path.join(X, 'Python')); T = os.path.join(S, 'ades_run'); q, z = os.path.join(T, 'a36.psv'), os.path.join(T, 'a36.xml'); open(q, 'w', encoding='utf-8', newline='\n').write(x); os.path.exists(z) and os.remove(z)
r = subprocess.run([sys.executable, '-m', 'ades.psvtoxml', q, z], capture_output=True, text=True, env=env, cwd=T, timeout=50); XSD = etree.XMLSchema(etree.parse(os.path.join(X, 'xsd', 'submit.xsd'))); ok = os.path.exists(z) and XSD.validate(etree.parse(z))
print(len(allr), 'positions', len(N), 'nights;', 'blocks', x.count('# observatory'), '; valid' if ok else 'INVALID ' + r.stderr[-300:] + str(XSD.error_log)[-300:], hashlib.sha256(x.encode()).hexdigest()[:16])
if ok: print('positions in the official XML:', len(etree.parse(z).findall('.//optical')), '; stations', sorted({e.text for e in etree.parse(z).findall('.//optical/stn')}))
