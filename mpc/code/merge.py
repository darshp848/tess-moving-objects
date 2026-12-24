"""Puts the second code beside the first (code 2 minus code 1) and recomputes chi2, rms. merge.py <object.json> <second.json> [write]"""
import json, sys, numpy as np
from datetime import datetime
J = json.load(open(sys.argv[1])); B = {p['image']: p for p in json.load(open(sys.argv[2]))['positions']}; w = len(sys.argv) > 3; big = 0
t = lambda s: datetime.fromisoformat(s.replace(' ', 'T').replace('Z', ''))
print('image            code2-code1 E,N (")  in sigma     code1 errors    dt(s)  S/N 1,2  mag  Gaia 1,2  residual E,N (")')
for p in J['positions'] + J.get('excluded', []):
    q = B.get(p['image'])
    if q is None or q.get('ra_deg') is None or p.get('ra_deg') is None: print(p['image'], 'no pair:', (p.get('reason') or 'no second measurement')[:90]); continue
    dx = (q['ra_deg'] - p['ra_deg']) * np.cos(np.radians(p['dec_deg'])) * 3600; dy = (q['dec_deg'] - p['dec_deg']) * 3600; ex, ey = max(p.get('rms_ra') or .1, q['rms_ra']), max(p.get('rms_dec') or .1, q['rms_dec'])
    p['code2_dra'], p['code2_ddec'] = round(dx, 4), round(dy, 4); f = '  <<<' if max(abs(dx), abs(dy)) > .1 or max(abs(dx) / ex, abs(dy) / ey) > 2 else ''
    kept = p in J['positions']; big = max(big, abs(dx), abs(dy)) if kept else big
    print(f"{p['image']} {dx:+.3f} {dy:+.3f}   {dx/ex:+.1f} {dy/ey:+.1f}   {p.get('rms_ra')} {p.get('rms_dec')}  {(t(q['utc_mid']) - t(p['utc_mid'])).total_seconds() if p.get('utc_mid') else 0:+.3f}  {p.get('sn')} {q.get('sn')}  {p.get('mag')}  {p.get('n_gaia')} {q.get('n_gaia')}  {p.get('res_ra')} {p.get('res_dec')}" + ('' if kept else '  EXCLUDED') + f)
R = np.array([[p['res_ra'], p['res_dec'], p['rms_ra'], p['rms_dec']] for p in J['positions']]); print('kept', len(R), 'nights', len({p['utc_mid'][:10] for p in J['positions']}), 'rms per axis %.4f' % np.sqrt((R[:, :2]**2).mean()), 'rms radial %.4f' % np.sqrt((R[:, :2]**2).sum(1).mean()), 'chi2 %.2f for %d numbers' % (((R[:, :2] / R[:, 2:])**2).sum(), 2 * len(R)), 'largest difference on one axis %.3f' % big, '| orbit', {k: v for k, v in J['orbit'].items() if not isinstance(v, (list, dict))})
if w: json.dump(J, open(sys.argv[1], 'w'), indent=1)
