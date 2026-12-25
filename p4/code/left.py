"""Everything measured that does not count, against the orbit of p4/orbits.json (places only; nothing here enters a fit). -> p4/left_out.json"""
import json, os, numpy as np, core; from astropy.time import Time
H = os.path.dirname(os.path.abspath(__file__)) + '/../'; O = json.load(open(H + 'orbits.json'))['objects']['A36']; X = np.array(O['barycentric_state_icrf']); T0 = O['epoch_jd_tdb']; g0 = round(T0 - core.TG) + core.TG
X0 = core.prop(X[:3].copy(), X[3:].copy(), g0, np.array([2 * g0 - T0]), core.P, core.MASS)[0] if abs(T0 - g0) > 1e-6 else X
def off(ra, de, mjd, stn): j = np.array([mjd + 2400000.5]); D = core.look(X0, g0, core.utc2tdb(j), core.ground(j, stn), core.P, core.MASS)[0]; u = D / np.linalg.norm(D); a, d = np.degrees(np.arctan2(u[1], u[0])) % 360, np.degrees(np.arcsin(u[2])); return round(float((ra - a) * np.cos(np.radians(d)) * 3600), 3), round(float((de - d) * 3600), 3)
acc = {a['image'] for a in json.load(open(H + 'accepted.json'))}; key = {}; out = []
for n in ('', '2', '3'): key.update(json.load(open(H + f'second/key{n}.json'))['key'])
stn = lambda n: 'T14' if n[0:4] == 'cfht' else '645' if n[:4] == 'sdss' else 'W84'
for f in ('first.json', 'first2.json', 'first3.json'):
    for n, r in json.load(open(H + f)).items():
        s = r if 'ra' in r else (r.get('sources') or [None])[0]
        if s is None: out.append(dict(image=n, program='first', result=r.get('error', 'no source in the region'))); continue
        m = r.get('mjd') or {'cfht-602495': 52163.40051632}.get(n); e = off(s['ra'], s['dec'], m, stn(n)) if m else None; out.append(dict(image=n, program='first', counts=n in acc, accepted=r.get('accepted', False), sn=s['sn'], mag=s.get('mag'), from_orbit_arcsec=e, rms=s['rms'], width=s['width'], ratio=s['ratio']))
for f in ('measured.json', 'measured2.json', 'measured3.json'):
    for m in json.load(open(H + 'second/' + f)):
        if key[m['id']]['what'] != 'P4' or 'utc_mid' not in m: continue
        for s in m.get('sources', []):
            e = off(s['ra'], s['dec'], Time(m['utc_mid']).mjd, stn(m['name']))
            if np.hypot(*e) < 1.5: out.append(dict(image=m['name'], id=m['id'], program='second', counts=m['name'] in acc, accepted=s.get('accepted', False), sn=s['sn'], from_orbit_arcsec=e, rms=s['err_total_arcsec'], width=s['width_rel_stars'], ratio=s['axis_ratio'], reason=s.get('reason')))
json.dump(out, open(H + 'left_out.json', 'w'), indent=1)
for o in sorted(out, key=lambda o: o['image']): print({k: v for k, v in o.items() if k != 'reason'})
