#!/usr/bin/env python3
"""Minor planets (MPC file) and JPL objects with similar i, node and perihelion.  elements_check.py I NODE QMIN QMAX [DI DNODE]"""
import sys, gzip, json, requests
I, N, q0, q1 = map(float, sys.argv[1:5]); di, dn = (map(float, sys.argv[5:7]) if len(sys.argv) > 6 else (4, 8)); n = 0
for l in gzip.open('/home/user/tess_cache/D/mpc/MPCORB.DAT.gz', 'rt', encoding='latin1'):
    if len(l) < 160: continue
    try: i, no, e, a = float(l[59:68]), float(l[48:57]), float(l[70:79]), float(l[92:103])
    except ValueError: continue
    if abs(i - I) < di and abs((no - N + 180) % 360 - 180) < dn and q0 < a * (1 - e) < q1: n += 1; print('MPC', l[166:194].strip(), 'H', l[8:13].strip(), f'a {a:.2f} e {e:.3f} i {i:.2f} node {no:.2f} peri {float(l[37:46]):.1f} M {float(l[26:35]):.1f}', l[20:25], 'arc', l[127:136].strip(), l[107:116])
print(n, 'in the MPC file')
c = [f'i|RG|{I - di}|{I + di}', f'q|RG|{q0}|{q1}']; d = requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params={'fields': 'full_name,H,M1,a,e,i,om,w,ma,epoch,first_obs,last_obs', 'sb-cdata': json.dumps({'AND': c})}, timeout=60).json()
r = [x for x in d.get('data', []) if abs((float(x[6]) - N + 180) % 360 - 180) < dn]; [print('JPL', x) for x in r]; print(len(r), 'at JPL')
