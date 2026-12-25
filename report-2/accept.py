"""New positions of A11 and A14: which ones do BOTH systems accept? Rule written 25 December 2026, about 00:20 UTC, after the places of GPT and of link-1 had been compared and before any result of second-1 was public:
 - GPT (astra_mpc/link_positions.json) and a Claude session (branch second-1, else link-1) each give S/N 5 or more in that single image;
 - the two places differ by at most 0.15 arcsec per axis and at most 3 times the combined error;
 - the two times agree within 1 s once both are in UTC (Pan-STARRS warp times are TAI: 35 s in 2012 to 2014, 34 s before July 2012);
 - neither session doubts the image (bad shape, blend, too bright, far off the orbit of the other nights);
 Changed at about 00:26 UTC, after the places of second-1 were locked and compared: (a) the Claude place must come from second-1, which measured blind; link-1 alone is no longer enough. This takes out the 2016 image of A11, which second-1 could not fetch. (b) The line that kept ZTF and Mt Lemmon images of A11 out is gone, so A11 and A14 have the same rule; it changes nothing, because second-1 does not label any of these three images 'seen'.
 The Claude place is written, with the larger of the two stated errors.
Usage: add_link.py [write]"""
import json, math, os, re, subprocess, sys
from datetime import datetime, timedelta
sys.stdout.reconfigure(encoding='utf-8'); S = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(S, 'tess-moving-objects')
DOUBTED = {'ztf_20200920367211_000653_zr_c06_o_q2_sciimg.fits': 'GPT: too bright, maybe blended', '2570633p': 'GPT: 4 sigma off the orbit; Claude (link-1): S/N 4.6'}
f = lambda s: datetime.fromisoformat(s.rstrip('Z')[:26])


def load(ref):
    r = subprocess.run(['git', '-C', G, 'show', 'origin/' + ref], capture_output=True)
    if r.returncode: return {}
    d = json.loads(r.stdout); d = d.get('objects', d); out = {}
    for o in ('A11', 'A14'):
        if isinstance(d.get('positions'), list): out[o] = [p for p in d['positions'] if p['object'] == o]; continue
        x = d.get(o) or d.get('TMOA' + o[1:]) or {}; out[o] = x.get('positions', x) if isinstance(x, dict) else x
    return out


A = json.load(open(os.path.join(S, 'astra_mpc', 'link_positions.json'))); SRC = [(n, load(r)) for n, r in (('second-1', 'second-1:second/positions.json'), ('link-1', 'link-1:link/positions.json'))]; ROWS = {'A11': [], 'A14': []}; PROG = lambda a: {'F51': 'Pan-STARRS1 3pi DR2 warp', '809': '088.C-0434(A)', 'I41': 'ZTF public survey', 'G96': 'Catalina Sky Survey'}.get(a['station']) or ('11BF25' if a['utc_mid'] < '2013' else '17BP99')
SUB = lambda a: 'wfi_111102_021509' if a['station'] == '809' else re.sub(r'_000(\d{3})_z(.)_c(\d\d)_o_q(\d)_sciimg$', r'_\1_z\2_c\3q\4', a['image'].replace('.fits.fz', '').replace('.fits', '').replace('.arch', '').replace('rings.v3.skycell.', 'ps1_')); print({n: {k: len(v) for k, v in d.items()} for n, d in SRC})
for a in A:
    o = a['object']; ta = f(a['utc_mid']); c = None
    for n, d in SRC:
        for p in d.get(o, []):
            if not p.get('utc_mid') or p.get('ra_deg') is None: continue
            dt = (f(p['utc_mid']) - ta).total_seconds(); tai = a['station'] == 'F51' and abs(dt - (34 if ta < datetime(2012, 7, 1) else 35)) < 1
            if abs(dt) < 1 or tai: c = (n, p, dt, tai); break
        if c: break
    if not c: print(o, a['image'][:44], '- no Claude measurement'); continue
    n, p, dt, tai = c; de, dn = (p['ra_deg'] - a['ra']) * 3600 * math.cos(math.radians(a['dec'])), (p['dec_deg'] - a['dec']) * 3600; se, sn = math.hypot(p['rms_ra'], a['sig_e']), math.hypot(p['rms_dec'], a['sig_n']); why = []
    if float(p['sn']) < 5: why.append('Claude S/N %.1f' % float(p['sn']))
    if a['sn'] < 5: why.append('GPT S/N %.1f' % a['sn'])
    if max(abs(de), abs(dn)) > .15 or abs(de) > 3 * se or abs(dn) > 3 * sn: why.append('places differ')
    if p.get('label', 'seen') != 'seen': why.append(n + ' says ' + p['label'] + (': ' + p['reason'] if p.get('reason') else ''))
    if a['image'] in DOUBTED: why.append(DOUBTED[a['image']])
    if n != 'second-1': why.append('not measured by the blind session')
    print(o, a['image'][:44], a['station'], a['utc_mid'][:10], '%s | S/N %.1f and %.1f | Claude minus GPT E %+.3f N %+.3f%s | %s' % (n, float(p['sn']), a['sn'], de, dn, ', time was in TAI' if tai else '', 'OUT: ' + '; '.join(why) if why else 'ok'))
    if why: continue
    q = next((x for x in SRC[1][1].get(o, []) if x['image'] == p['image'] and x.get('mag')), {}); p = dict(p, mag=q.get('mag'), mag_err=q.get('mag_err'), program=PROG(a), band=p.get('band') or q.get('band'))
    u = f(p['utc_mid']) - timedelta(seconds=round(dt) if tai else 0); b = (p.get('band') or '')[:1]; mag = p.get('mag') if b in 'grizy' and b else None
    ROWS[o].append(['', 'TMO' + o, SUB(a) if a['station'] != 'T14' else 'cfht_' + a['image'].rstrip('p') + '-' + b, 'CCD', a['station'], u.isoformat(timespec='milliseconds') + 'Z', '%.7f' % p['ra_deg'], '%+.7f' % p['dec_deg'],
                    '%.3f' % max(p['rms_ra'], a['sig_e']), '%.3f' % max(p['rms_dec'], a['sig_n']), 'Gaia3', '%.2f' % mag if mag else '', '%.2f' % (p.get('mag_err') or .1) if mag else '', 'P' + b if mag else '', 'PS1_DR2' if mag else '', '%.0f' % float(p.get('exptime_s') or 0) if p.get('exptime_s') else '', ' '.join(x for x in (str(p.get('program') or ''), ('expnum ' + a['image'].rstrip('p')) if a['station'] == 'T14' else 'image ' + SUB(a)) if x)])
for o, r in ROWS.items(): print(o, len(r), 'accepted'); [print('  ', '|'.join(x)) for x in r]
if sys.argv[1:] == ['write']:
    E = os.path.join(S, 'astra_mpc', 'extra.json'); X = json.load(open(E, encoding='utf-8')); old = {k: [x for x in v if x[4] == 'W84'] for k, v in X.items()}
    for o, r in ROWS.items():
        if r and (o == 'A11' or 'A14' in os.environ.get('ALSO', '')): X[o] = old.get(o, []) + r
    json.dump(X, open(E, 'w', encoding='utf-8'), indent=1); print('written', {k: len(v) for k, v in X.items()})
