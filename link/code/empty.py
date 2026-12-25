"""Is the place of each detection empty in the CFHT frames of other nights?"""
import sys, json, pickle, os; sys.path.insert(0, 'link/code'); import measure1 as M, __main__; __main__.PSF = M.PSF; import numpy as np
D = json.load(open('link/positions.json'))['A11']['positions']; F = {k: pickle.load(open(f'/tmp/w/m/out/{k}.pkl', 'rb')) for k in ('1525521p', '2164376p', '2165468p', '2165469p', '2229696p') if os.path.exists(f'/tmp/w/m/out/{k}.pkl')}; R = {}
for p in D:
    for k, f in F.items():
        if k == p['image'] or abs(p['ra_deg'] - f['r0']) > .3: continue
        e = M.empty(f, p['ra_deg'], p['dec_deg'])
        if e['on_chip']: zp = (f.get('zp') or {}).get('zp'); w = 10**(-.4 * (p['mag'] - zp)) / e['sd'] if zp and p['mag'] else None; R.setdefault(p['image'], []).append(dict(image=k, night=str(f['start'])[:10], sn_max=round(e['sn_max'], 1), would_be=w and round(w, 1))); print(p['image'], p['utc_mid'][:10], R[p['image']][-1])
json.dump(R, open('link/work/A11_empty.json', 'w'), indent=1)
