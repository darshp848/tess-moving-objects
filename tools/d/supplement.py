"""Orbits of objects reported since November 2026 that may lack a designation. Sources: SkyDex repository (includes the
GCT list of Cerati), Giorgi (Zenodo 25157200, Table S1), and the table in LITERATURE.md on `lead`.
Usage: supplement.py DATADIR SKYDEX_CLONE  ->  DATADIR/supp.json.  Orbits without an anomaly get M = null (path only)."""
import csv, json, sys
from pathlib import Path
D, G = Path(sys.argv[1]), Path(sys.argv[2])
SYN = dict(a=['a_au', 'a'], e=['e'], i=['i_deg', 'i', 'inc_deg'], node=['node_deg', 'node'], peri=['peri_deg', 'peri', 'argp_deg', 'arg_per'],
           M=['M0_deg', 'M_deg', 'M0', 'mean_anomaly_deg', 'M'], Tp=['Tp'], epoch=['epoch_jd_tdb', 'epoch_jd', 'epoch_mjd_tdb', 'epoch_mjd', 'epoch', 'epoch_jd_tt'], H=['H_V', 'H_V_x05', 'H_r', 'H_mpc'])
NAME = ['id', 'label', 'object', 'name', 'candidate', 'desig', 'designation', 'code', 'target', 'catalogue_name', 'mpc_designation']
out, skip = [], 0
def load(f, src):
    global skip
    n = 0
    for r in csv.DictReader(open(f, encoding='utf8', errors='replace')):
        g = {}
        for k, names in SYN.items():
            for c in names:
                try: g[k] = float(r[c]); break
                except (KeyError, TypeError, ValueError): pass
        if not all(k in g for k in ('a', 'e', 'i', 'node', 'peri')): skip += 1; continue
        if g['a'] > 0 and g['a'] < 4 or not 0 <= g['e'] < 1 or g['a'] < 0: continue
        t = g.get('epoch')
        if t is not None and t < 1e5: t += 2400000.5
        if 'M' not in g and 'Tp' in g and t:
            T = g['Tp']+(2400000.5 if g['Tp'] < 1e5 else 0); g['M'] = (t-T)*0.9856076686/g['a']**1.5
        nm = next((r[c] for c in NAME if r.get(c)), '?')
        out.append(dict(name=nm, mpc=r.get('mpc_designation') or r.get('post_link_designation') or '', a=g['a'], e=g['e'], i=g['i'], node=g['node'], peri=g['peri'], M=g.get('M') if t else None, epoch=t, H=g.get('H'), src=src)); n += 1
    print(n, src)
load(D/'supp/Table_S1_catalogue.csv', 'Giorgi Zenodo 25157200')
bad = ('gaia', 'roman-1020', 'bps-cs', 'orbit_clones', '2025-nz546', 'subaru-decam-43', 'main-belt', 'asteroid-arcs')
for f in sorted(G.glob('findings/**/*.csv')):
    if any(b in str(f) for b in bad) or f.stat().st_size > 5e6: continue
    h = open(f, encoding='utf8', errors='replace').readline().strip().split(',')
    if all(any(c in h for c in SYN[k]) for k in ('a', 'e', 'i', 'node', 'peri')): load(f, 'SkyDex '+f.parent.name)
for l in """GCT0514 54.63 .825 63.99 26.36 31.51 11.8
P9c0002 39.85 .226 29.01 2.10 61.62 7.2
DTN0002 49.60 .423 33.95 227.17 287.21 6.5""".splitlines():
    n, *v = l.split(); a, e, i, no, w, H = map(float, v)
    if not any(o['name'] == n for o in out): out.append(dict(name=n, mpc='', a=a, e=e, i=i, node=no, peri=w, M=None, epoch=None, H=H, src='LITERATURE.md on lead'))
# circular stand-in where the perihelion is not given
out.append(dict(name='DTN0001', mpc='', a=42.0, e=.001, i=41.56, node=343.2, peri=0., M=None, epoch=None, H=4.2, src='LITERATURE.md on lead (perihelion not given, circle used)'))
json.dump(out, open(D/'supp.json', 'w')); print(len(out), 'orbits,', sum(o['M'] is None for o in out), 'without anomaly; rows skipped for missing elements', skip)
