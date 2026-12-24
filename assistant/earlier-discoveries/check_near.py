"""Rows of Table S1 near our 13 orbits, with full elements and the size of the mismatch."""
import csv, io, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
u = 'https://zenodo.org/api/records/25157200/files/Table_S1_catalogue.csv/content'
t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-script'}), timeout=40).read().decode()
# name: i, node, a, e, distance when seen, year
O = {'A1': (27.878, 98.645, 45.69, .164, 42.2, 2020), 'A2': (38.72, 218.552, 33.28, .364, 23.5, 2019.8), 'A3': (16.802, 335.62, 39.19, .103, 35.3, 2019.9), 'A4': (18.473, 237.467, 41.6, .128, 38.8, 2019), 'A5': (30.86, 267.0, 47.6, .065, 45.6, 2019),
     'A6': (18.956, 122.281, 20.28, .348, 13.9, 2018.9), 'A7': (31.512, 300.153, 27.56, .357, 20.6, 2019.9), 'A8': (12.445, 56.645, 8.8, .177, 7.3, 2018.7), 'A9': (151.4, 70.33, None, 1.0, 17.5, 2019.4), 'A10': (7.472, 288.68, 42.85, .882, 5.1, 2019.8),
     'A11': (16.885, 304.774, 54.32, .355, 35.4, 2019.9), 'A12': (29.0, 118.0, 14.7, .52, 7.2, 2018.6), 'A13': (19.108, 27.361, 68.94, .537, 37.6, 2020)}
for q in csv.DictReader(io.StringIO(t)):
    try: i, n, a, e = (float(q[k]) for k in ('i_deg', 'node_deg', 'a_au', 'e'))
    except ValueError: continue
    for k, v in O.items():
        w = 3 if k == 'A12' else 1
        d = (n - v[1] + 180) % 360 - 180
        if abs(i - v[0]) < w and abs(d) < 2 * w:
            print(f"{k:4s} {q['catalogue_name']} {q['mpc_designation'] or q['other_search_id'] or 'no name'} | i {i:.2f} (ours {v[0]}) node off {d:+.2f} | a {a:.1f} (ours {v[2]}) e {e:.2f} (ours {v[3]}) q {a*(1-e):.1f} | distance {float(q['r_bary_au']):.1f} (ours {v[4]})")
