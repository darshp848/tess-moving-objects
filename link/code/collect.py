"""Puts passing measurements into link/positions.json (layout of tasks/mpc-report.md)."""
import json, sys; K = dict(A11=['1522055p', '1525521p', 'k4m_160126_032550', '2164376p', '2165468p', '2165469p', '2170829p', '2229696p', '2229697p']); import os
old = json.load(open('link/positions.json')); P = {}
for o, ks in K.items():
    L = []
    for k in ks:
        f = f'/tmp/w/m/out/{k}.json'
        if not os.path.exists(f): continue
        m = json.load(open(f)); 
        if 'sn' not in m or m['sn'] < 5 or m['n_gaia'] < 15 or not .7 <= m['width'] <= 1.4 or m['edge_px'] < 10 or m['nmask']: print('left out', k, {a: m.get(a) for a in ('sn', 'n_gaia', 'width', 'edge_px', 'nmask')}); continue
        c = k.startswith('k4m'); p = dict(image=k, stn=m['stn'], utc_mid=m['mid'] + 'Z', ra_deg=round(m['ra'], 7), dec_deg=round(m['dec'], 7), rms_ra=round(m['rms'][0], 3), rms_dec=round(m['rms'][1], 3), sn=round(m['sn'], 1), mag=m['mag'] and round(m['mag'], 2), mag_err=m['mag_err'] and round(m['mag_err'], 2), band=m['band'], exptime_s=round(m['exptime'], 2), program=m['program'], expnum='64166' if c else m['expnum'], n_gaia=m['n_gaia'], width_ratio=round(m['width'], 2), telescope='Mayall 4 m, Mosaic3 (MzLS)' if c else 'CFHT MegaCam', chip=m['chip'], code2_dra=None, code2_ddec=None)
        q = [a for a in old.get(o, {}).get('positions', []) if a['image'] == k and a.get('code2_dra') is not None]; p.update({a: q[0][a] for a in ('code2_dra', 'code2_ddec')} if q else {}); L.append(p)
    P[o] = dict(object=o, trkSub='TMO' + o, positions=L)
for o in old: P.setdefault(o, old[o])
json.dump(P, open('link/positions.json', 'w'), indent=1); print({o: [(p['image'], p['sn']) for p in v['positions']] for o, v in P.items()})
