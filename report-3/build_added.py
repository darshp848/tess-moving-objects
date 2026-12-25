"""Files with the ADDED positions only (never one that was sent before). Place: blind session second-2; error: the larger of the two; time and program: arcs-1 (times of both agree within 0.1 s). Checks each with the official ADES tools. Sends nothing."""
import collections, json, math, os, re, subprocess, sys
from datetime import datetime
from lxml import etree
sys.stdout.reconfigure(encoding='utf-8'); H = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(H); G = os.path.join(S, 'tess-moving-objects'); OUT = os.path.join(S, 'mpc_added'); os.makedirs(OUT, exist_ok=True)
show = lambda r: json.loads(subprocess.run(['git', '-C', G, 'show', 'origin/' + r], capture_output=True, check=True).stdout)
K = json.load(open(os.path.join(H, 'key.json'))); ACC = json.load(open(os.path.join(H, 'accepted.json')))['ok']; HELD = {'M04': 'second-2 could not rule out a faint fixed source (S/N 7.2 in a stack that holds the same exposures)'}
B = {p['id']: p for p in show('second-2:second-2/positions.json')['places']}; A = {(o, p['image']): p for o, v in show('arcs-1:arcs/positions.json').items() for p in (v if isinstance(v, list) else v.get('positions', []))}
COL = 'permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks'
STN = {'W84': ('Cerro Tololo-DECam', 'Blanco 4m', '4.0', '0.263', 'DECam images, NOIRLab archive'), 'T14': ('Canada-France-Hawaii Telescope, Maunakea', 'CFHT 3.6m', '3.58', '0.187', 'CFHT MegaCam images, CADC archive')}
IDS = json.load(open(os.path.join(S, 'mpc_ids.json'))); R = collections.defaultdict(list); old = {}
for i in ACC:
    if i in HELD: continue
    k, b = K[i], B[i]; a = A[(k['object'], k['arcs_image'])]; t = 'TMOA%02d' % int(k['object'][1:]); assert b['label'] == 'seen' and k['kind'] == 'real'
    sub = ('CFHT_MegaCam_' if a['stn'] == 'T14' else 'DECam_') + str(a['expnum']) + ('' if a['stn'] == 'T14' else '_' + a['chip']); u = datetime.fromisoformat(a['utc_mid'].rstrip('Z')); m = max(a['mag_err'], b['mag_err'], .05)
    R[t].append(['', t, sub, 'CCD', a['stn'], u.strftime('%Y-%m-%dT%H:%M:%S.') + f'{u.microsecond // 1000:03d}Z', f"{b['ra_deg']:.7f}", f"{b['dec_deg']:+.7f}", f"{max(a['rms_ra'], b['err_ra_arcsec']):.3f}", f"{max(a['rms_dec'], b['err_dec_arcsec']):.3f}", 'Gaia3', f"{a['mag']:.2f}", f'{m:.2f}', 'P' + a['band'], 'PS1_DR2', f"{a['exptime_s']:.0f}", f"{a['program']} expnum {a['expnum']}"])
X = os.path.join(S, 'ades_official', 'ADES-Master'); env = dict(os.environ, PYTHONPATH=os.path.join(X, 'Python')); XSD = etree.XMLSchema(etree.parse(os.path.join(X, 'xsd', 'submit.xsd'))); T = os.path.join(S, 'ades_run')
for t, rows in sorted(R.items()):
    sent = [l.split('|') for l in open(os.path.join(S, 'mpc_final', t + '.psv'), encoding='utf-8') if l.startswith('|' + t)]; g = lambda c: datetime.fromisoformat(c[5].rstrip('Z')).timestamp(); rows.sort(key=lambda c: c[5]); assert all(abs(g(c) - g(o)) > 20 for c in rows for o in sent), 'sent before'
    assert len({c[4] for c in rows}) == 1; n, tel, ap, px, what = STN[rows[0][4]]; N = len({c[5][:10] for c in rows}); y = (rows[0][5][:4], rows[-1][5][:4])
    L = ['# version=2022', '# observatory', f'! mpcCode {rows[0][4]}', f'! name {n}', '# submitter', '! name D. Patel', '# measurers', '! name D. Patel', '# telescope', f'! name {tel}', '! design Reflector', f'! aperture {ap}', '! detector CCD', f'! pixelScale {px}', '# comment',
         f"! line Archival {what}, {N} night{'s' if N > 1 else ''}, {y[0] if y[0] == y[1] else y[0] + ' to ' + y[1]}.", f'! line Added to the {len(sent)} positions of {t} sent before:', f'! line submission {IDS[t]}.', '! line One orbit fits all of them. None is repeated here. Times are mid-exposure.',
         '! line Search, measurements and checks were done with AI tools.', '! line Each position was measured by two separate sessions of Claude (Anthropic).', '! line No astronomer has checked them.', '! line All code, measurements and checks: https://github.com/darshp848/tess-moving-objects', COL] + ['|'.join(c) for c in rows]
    x = '\n'.join(L) + '\n'; assert all(len(l) <= 107 for l in L if l.startswith('! line')) and '@' not in x; p = os.path.join(OUT, t + '.psv'); open(p, 'w', encoding='utf-8', newline='\n').write(x)
    q, z = os.path.join(T, t + '_add.psv'), os.path.join(T, t + '_add.xml'); open(q, 'w', encoding='utf-8', newline='\n').write(x); os.path.exists(z) and os.remove(z); r = subprocess.run([sys.executable, '-m', 'ades.psvtoxml', q, z], capture_output=True, text=True, env=env, cwd=T, timeout=50)
    d = etree.parse(z) if os.path.exists(z) and os.path.getsize(z) else None; import hashlib
    print(t, len(rows), 'positions', N, 'nights', 'valid' if d is not None and XSD.validate(d) else 'INVALID ' + str(XSD.error_log.last_error if d is not None else r.stderr[-200:]), hashlib.sha256(x.encode()).hexdigest()[:16]); print('\n'.join('|'.join(c) for c in rows))
