"""Compares the locked blind places of second-2 with those of arcs-1 by the rule in tasks/mpc-final-3.md (branch report-3, pushed 01:37 UTC, before second-2 started). Writes accepted.json. Sends nothing."""
import json, math, os, subprocess, sys
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8'); H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(os.path.dirname(H), 'tess-moving-objects')
show = lambda r: json.loads(subprocess.run(['git', '-C', G, 'show', 'origin/' + r], capture_output=True, check=True).stdout)
f = lambda s: datetime.fromisoformat(s.rstrip('Z')[:26]); K = json.load(open(os.path.join(H, 'key.json')))
B = {(p['id'] if 'id' in p else None): p for p in show('second-2:second-2/positions.json')['places']}
A = {(o, p['image']): p for o, v in show('arcs-1:arcs/positions.json').items() for p in (v if isinstance(v, list) else v.get('positions', []))}
ok, out = [], []
for n in sorted(K, key=lambda n: (K[n]['kind'], K[n]['object'], A[(K[n]['object'], K[n]['arcs_image'])]['utc_mid'])):
    k, b = K[n], B[n]; a = A[(k['object'], k['arcs_image'])]
    if k['kind'] == 'control': print(f"{n} control {k['arcs_image']:26} {b['label']:13} S/N {b.get('snr')} | {str(b.get('doubts'))[:150]}"); continue
    why = []; d = ''
    if b['label'] != 'seen': why.append(b['label'])
    if b.get('snr') and b['snr'] < 5: why.append(f"S/N {b['snr']}")
    if b.get('ra_deg') is not None:
        de = (b['ra_deg'] - a['ra_deg']) * 3600 * math.cos(math.radians(a['dec_deg'])); dn = (b['dec_deg'] - a['dec_deg']) * 3600
        if b.get('err_ra_arcsec'):
            se, sn = math.hypot(a['rms_ra'], b['err_ra_arcsec']), math.hypot(a['rms_dec'], b['err_dec_arcsec']); d = f"diff {de:+.3f} {dn:+.3f} ({abs(de) / se:.1f}, {abs(dn) / sn:.1f} sigma)"
            if max(abs(de), abs(dn)) > .15 or abs(de) > 3 * se or abs(dn) > 3 * sn: why.append('places differ')
        else: d = f'diff {de:+.3f} {dn:+.3f}, no error given'; why.append('no error')
        t = (f(b['utc_mid']) - f(a['utc_mid'])).total_seconds(); d += f' dt {t:+.2f} s'
        if abs(t) > 1: why.append('times differ')
    print(f"{n} {k['object']:4}{k['arcs_image']:26} {b['label']:11} S/N {b.get('snr')} vs {a['sn']} {d} {'OUT: ' + ', '.join(why) if why else 'ok'}\n      fails {b.get('rule_fails')} | {str(b.get('doubts'))[:330]}")
    (out if why else ok).append(n)
print(len(ok), 'accepted by the numbers', len(out), 'out'); json.dump({'ok': ok, 'out': out}, open(os.path.join(H, 'accepted.json'), 'w'))
