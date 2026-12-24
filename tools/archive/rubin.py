"""Rubin alerts near the 2026 paths, asked of the open Fink service. python rubin.py OUT"""
import requests, json, time, sys, csv, numpy as np
U = 'https://api.lsst.fink-portal.org/api/v1/conesearch'; R = {}
def ask(r, d):
    for k in range(5):
        try:
            z = requests.get(U, params=dict(ra=r, dec=d, radius=3600, n=100), timeout=120)
            if z.ok and isinstance(z.json(), list): return len(z.json())
        except (requests.RequestException, ValueError): pass
        time.sleep(3 + 3 * k)
    return None
for n in ('s17', 'p4', 'peak3'):
    P = [(float(v['ra_deg']), float(v['dec_deg'])) for v in csv.DictReader(open(f'../../results/archive/{n}_places_2026.csv'))]; C = []
    for r, d in P:
        if not any(np.hypot((r - a) * np.cos(np.radians(d)), d - b) < .7 for a, b in C): C.append((r, d))
    R[n] = [(round(r, 3), round(d, 3), ask(r, d)) for r, d in C]; print(n, 'circles of 1 deg', len(C), 'objects with alerts:', [v[2] for v in R[n]], flush=True)
R['control'] = [(r, d, ask(r, d)) for r, d in ((35.7, -4.7), (53.1, -28.1))]; print('control fields', R['control']); json.dump(R, open(sys.argv[1], 'w'), indent=0)
