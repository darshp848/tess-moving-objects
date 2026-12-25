"""Adds the helpers' accepted positions (A32, A5) to positions.json, and the second code's differences for all."""
import json, os, numpy as np, pred
F = pred.R / 'positions.json'; P = json.load(open(F))
for o in ('A32', 'A5'):
    d = json.load(open(pred.R / f'work/{o}_new.json')); d = d.get(o, d); P[o] = dict(object=o, trkSub='TMO' + o, positions=[{('miss_from_old_orbit' if k == 'x' else k): v for k, v in p.items() if k not in ('rules', 'miss_east', 'miss_north', 'prediction_err', 'miss_chi2_of_2')} | dict(miss_from_old_orbit=[p['miss_east'], p['miss_north']], error_of_old_orbit=p['prediction_err']) for p in d['positions']])
P.setdefault('A13', dict(object='A13', trkSub='TMOA13', positions=[]))
ALIAS = {'c4d_150308_025451': 'decam-419326-N10', 'c4d_150308_025752': 'decam-419327-N10'}; R = {}
for f in ('result_1', 'result_2', 'result_3'):
    if os.path.exists(f'/tmp/w/second/{f}.json'): R.update({r['id']: r for r in json.load(open(f'/tmp/w/second/{f}.json'))})
for o in P:
    for p in P[o]['positions']:
        r = R.get(ALIAS.get(p['image'], p['image'])); s = (r or {}).get('sources') or []
        if s: q = min(s, key=lambda q: np.hypot((q['ra'] - p['ra_deg']) * np.cos(np.radians(p['dec_deg'])), q['dec'] - p['dec_deg'])); p['code2_dra'] = round((q['ra'] - p['ra_deg']) * np.cos(np.radians(p['dec_deg'])) * 3600, 3); p['code2_ddec'] = round((q['dec'] - p['dec_deg']) * 3600, 3); p['code2_sn'] = round(float(q['sn']), 1)
json.dump(P, open(F, 'w'), indent=1); print({o: [(p['image'], p['utc_mid'][:10], p['sn'], p['code2_dra'], p['code2_ddec']) for p in P[o]['positions']] for o in P})
