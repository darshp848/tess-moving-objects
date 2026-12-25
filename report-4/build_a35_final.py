"""TMOA35.psv, final. First program: open/positions.json (branch open-1) and three/positions.json (branch three-1). Second program: open/second/measured.json (object Q) and three/second/measured.json (measured before its author saw any result).
Rule, the one used for A19, A24 and A32: both programs S/N 5 or more; each passes its own rules; at most 0.15 arcsec per axis and 3 combined errors apart; times within 1 s; no session names a doubt that the source may be something else.
The place of the second program is written, with the larger error. A magnitude is given only for a band that was tied to stars of the same band (not for VR). Sends nothing."""
import hashlib, json, math, os, subprocess, sys
from datetime import datetime, timedelta
from lxml import etree
sys.stdout.reconfigure(encoding='utf-8'); H = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(H); G = os.path.join(S, 'tess-moving-objects'); OUT = os.path.join(S, 'mpc_a35'); os.makedirs(OUT, exist_ok=True)
show = lambda r: json.loads(subprocess.run(['git', '-C', G, 'show', 'origin/' + r], capture_output=True, check=True).stdout)
A = show('three-1:three/positions.json')['A35']; A = A['positions'] if isinstance(A, dict) else A
B1 = {m['name']: m for m in show('open-1:open/second/measured.json')['measurements'] if m['object'] == 'Q'}; B2 = {m['name'].replace('_ori', ''): m for m in show('three-1:three/second/measured.json')}
DOUBT = {'dec107296': 'reviewer: weak single raw frame of 30 s, 0.4 to 0.6 mag brighter than expected', 'c4d_140808_053146': 'reviewer: badly chosen frame, 0.26 arcsec off the orbit, frames of that night must not be used alone',
         'c4d_190603_100206': 'fails the axis-ratio limit of the first program', 'c4d_230703_095542': 'fails the axis-ratio limit of the first program, S/N near 5 in both'}
rows, table = [], []
for a in A:
    n, why = a['image'], []; c = math.cos(math.radians(a['dec_deg']))
    if n in B1: b = B1[n]; b = dict(ra=b['ra'], dec=b['dec'], err=b['err_as'], sn=b['sn'], ok=b['use'] and b['passes_point_and_empty'], t=datetime(1858, 11, 17) + timedelta(days=b['mid_mjd_utc']))
    else:
        m = B2.get(n) or next(v for k, v in B2.items() if k.startswith(f"decam-{a.get('expnum')}-") and k.endswith('-' + a['chip'])); s = min(m['sources'], key=lambda s: math.hypot((s['ra'] - a['ra_deg']) * c, s['dec'] - a['dec_deg'])); b = dict(ra=s['ra'], dec=s['dec'], err=s['err_total_arcsec'], sn=s['sn'], ok=True, t=datetime.fromisoformat(m['utc_mid'].rstrip('Z')))
    de, dn = (b['ra'] - a['ra_deg']) * 3600 * c, (b['dec'] - a['dec_deg']) * 3600; se, sd = math.hypot(a['rms_ra'], b['err'][0]), math.hypot(a['rms_dec'], b['err'][1]); t = datetime.fromisoformat(a['utc_mid'].rstrip('Z')); dt = (b['t'] - t).total_seconds()
    if a.get('code2_dra') is not None: assert abs(de - a['code2_dra']) < .003 and abs(dn - a['code2_ddec']) < .003, (n, de, dn, a['code2_dra'], a['code2_ddec'])
    if a['sn'] < 5 or b['sn'] < 5: why.append(f"S/N under 5 in one program ({min(a['sn'], b['sn']):.1f})")
    if not b['ok']: why.append('fails a rule of the second program')
    if max(abs(de), abs(dn)) > .15 or abs(de) > 3 * se or abs(dn) > 3 * sd: why.append('the two places differ by more than 0.15 arcsec')
    if abs(dt) > 1: why.append('times differ')
    if n in DOUBT: why.append(DOUBT[n])
    table.append(f"| {n} | {t:%Y-%m-%d %H:%M:%S} | {a['stn']} | {a['band']} | {a['sn']:.1f}, {b['sn']:.1f} | {de:+.3f}, {dn:+.3f} | {'**out:** ' + '; '.join(why) if why else 'in'} |"); print(table[-1], f'dt {dt:+.2f}')
    if why: continue
    bands = {'g': 'Pg', 'r': 'Pr', 'i': 'Pi', 'z': 'Pz'}; q = a['band'] in bands
    rows.append([a['stn'], ['', 'TMOA35', n, 'CCD', a['stn'], t.strftime('%Y-%m-%dT%H:%M:%S.') + f'{t.microsecond // 1000:03d}Z', f"{b['ra']:.7f}", f"{b['dec']:+.7f}", f"{max(a['rms_ra'], b['err'][0]):.3f}", f"{max(a['rms_dec'], b['err'][1]):.3f}", 'Gaia3',
                 f"{a['mag']:.2f}" if q else '', f"{max(a['mag_err'], .05):.2f}" if q else '', bands.get(a['band'], ''), 'PS1_DR2' if q else '', f"{a['exptime_s']:.0f}", a['program'] + (f" expnum {a['expnum']}" if a.get('expnum') else '')]])
rows.sort(key=lambda r: r[1][5]); allr = [r[1] for r in rows]; N = len({c[5][:10] for c in allr}); one = sum(sum(d[5][:10] == n for d in allr) == 1 for n in {c[5][:10] for c in allr})
TEL = {'W84': ('Cerro Tololo-DECam', 'Blanco 4m', '4.0', '0.263'), 'X11': ('VLT Survey Telescope, Paranal', 'VST 2.6m', '2.6', '0.21')}
NOTE = [f'Archival images of DECam and the VST, {N} nights, {allr[0][5][:4]} to {allr[-1][5][:4]}.', 'One orbit fits all positions. Times are mid-exposure.', 'We found it from a signal in TESS images (Sector 69).', 'The image of 2016-09-01 is from a search for distant objects (2016B-0288);', 'its team may already have this object. We found no published record of it.', f'{one} of {N} nights have a single position: these are archival images.',
        'Search, measurements and checks were done with AI tools (Claude and GPT).', 'No astronomer has checked them.', 'All data and code: https://github.com/darshp848/tess-moving-objects']
L = ['# version=2022']
for stn in ('W84', 'X11'):
    k = [r[1] for r in rows if r[0] == stn]; w = TEL[stn]
    if not k: continue
    L += ['# observatory', f'! mpcCode {stn}', f'! name {w[0]}', '# submitter', '! name D. Patel', '# measurers', '! name D. Patel', '# telescope', f'! name {w[1]}', '! design Reflector', f'! aperture {w[2]}', '! detector CCD', f'! pixelScale {w[3]}', '# comment'] + [f'! line {n}' for n in NOTE]
    L += ['permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks'] + ['|'.join(c) for c in k]
x = '\n'.join(L) + '\n'; open(os.path.join(OUT, 'TMOA35.psv'), 'w', encoding='utf-8', newline='\n').write(x); open(os.path.join(OUT, 'table.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(table) + '\n')
X = os.path.join(S, 'ades_official', 'ADES-Master'); env = dict(os.environ, PYTHONPATH=os.path.join(X, 'Python')); T = os.path.join(S, 'ades_run'); q, z = os.path.join(T, 'a35f.psv'), os.path.join(T, 'a35f.xml'); open(q, 'w', encoding='utf-8', newline='\n').write(x); os.path.exists(z) and os.remove(z)
r = subprocess.run([sys.executable, '-m', 'ades.psvtoxml', q, z], capture_output=True, text=True, env=env, cwd=T, timeout=50); XSD = etree.XMLSchema(etree.parse(os.path.join(X, 'xsd', 'submit.xsd'))); ok = os.path.exists(z) and XSD.validate(etree.parse(z))
print(len(allr), 'positions', N, 'nights;', 'blocks', x.count('# observatory'), '; valid' if ok else 'INVALID ' + r.stderr[-300:] + str(XSD.error_log)[-300:], hashlib.sha256(x.encode()).hexdigest()[:16])
if ok: print('positions in the official XML:', len(etree.parse(z).findall('.//optical')), '; stations', sorted({e.text for e in etree.parse(z).findall('.//optical/stn')}))
