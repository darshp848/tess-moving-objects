"""Draft report files in the form of assistant/report/signal3_positions.psv, one per station, from mpc/<object>.json. Nothing is sent.
Use: make_psv.py <mpc folder> <object> ; then check with the official ADES tools offline (psvtoxml, submit schema)."""
import json, sys, os
D, ob = sys.argv[1:3]; J = json.load(open(f'{D}/{ob}.json')); sec = {'A19': 'Sectors 9, 35 and 62', 'A27': 'Sector 3', 'A32': 'Sectors 10 and 37'}[ob]
TEL = {'W84': ('Cerro Tololo-DECam', 'Blanco 4m', '4.0', '0.263', 'DECam images, NOIRLab Astro Data Archive'), 'T14': ('Canada-France-Hawaii Telescope, Maunakea', 'CFHT 3.6m', '3.58', '0.187', 'CFHT MegaCam images, CADC archive')}
f = lambda v, n: '' if v is None else f'{v:.{n}f}'
for st in sorted({p['stn'] for p in J['positions']}):
    P = sorted((p for p in J['positions'] if p['stn'] == st), key=lambda p: p['utc_mid']); T = TEL[st]; nt = [p['utc_mid'][:10] for p in P]; one = sum(nt.count(n) == 1 for n in set(nt)); y = (nt[0][:4], nt[-1][:4])
    C = [f"Archival {T[4]}, {len(set(nt))} night{'s' if len(set(nt)) > 1 else ''}, {y[0] if y[0] == y[1] else y[0] + ' to ' + y[1]}.", 'One orbit fits all positions. Times are mid-exposure.', f'Also seen in TESS images ({sec}).'] + ([f"{one} night{'s have' if one > 1 else ' has'} a single position: these are archival images and cannot be repeated."] if one else []) + \
        ['Search, measurements and checks were done with AI tools (Claude, some reviews by GPT).', 'All code, measurements and checks: https://github.com/darshp848/tess-moving-objects']
    assert max(map(len, C)) <= 100
    L = ['# version=2022', '# observatory', f'! mpcCode {st}', f'! name {T[0]}', '# submitter', '! name [submitter]', '# measurers', '! name [submitter]', '# telescope', f'! name {T[1]}', '! design Reflector', f'! aperture {T[2]}', '! detector CCD', f'! pixelScale {T[3]}', '# comment'] + ['! line ' + c for c in C]
    L.append('permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks')
    for p in P:
        m = p.get('mag') is not None; b = p.get('band') or ''; b = b if b.startswith('P') else 'P' + b[:1]; t = p['utc_mid'].replace(' ', 'T'); t = t if t.endswith('Z') else t + 'Z'
        L.append('|'.join(['', J['trkSub'], p['image'], 'CCD', st, t, f(p['ra_deg'], 7), f"{p['dec_deg']:+.7f}", f(p['rms_ra'], 3), f(p['rms_dec'], 3), 'Gaia3', f(p['mag'], 2) if m else '', f(p['mag_err'], 2) if m else '', b if m else '', 'PS1_DR2' if m else '', f"{p['exptime_s']:g}", f"{p.get('program') or ''} expnum {p['expnum']}".strip()]))
    fn = f'{D}/{ob}_{st}.psv'; open(fn, 'w', newline='\n').write('\n'.join(L) + '\n'); print(fn, len(P), 'positions')
