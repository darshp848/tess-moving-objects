"""Known? By place: linked detections and orbits of the reported lists against the ground orbit. places.py FIT.npz"""
import sys, csv, gzip, json, numpy as np, orb, arch; D = '/home/user/pairA_data/'; Z = np.load(sys.argv[1]); X, V = Z['X'][:1], Z['V'][:1]
g = np.arange(56200., 61500., 1.); r, d, _ = orb.seen(X, V, *orb.ctio(g + 2400000.5)); ra = np.unwrap(np.radians(r[0])); de = np.radians(d[0]); c = lambda n: n if n else 'nan'
B = []; n = 0
for q in csv.DictReader(open('/home/user/mlog/ext2/Table_S5_linked_detections.csv')):
    n += 1; m = float(q['mjd_mid_utc'])
    if not g[0] < m < g[-1]: continue
    a, b = np.interp(m, g, ra), np.interp(m, g, de); s = np.degrees(np.hypot((np.radians(float(q['ra_deg'])) - a + np.pi) % (2 * np.pi) - np.pi, 0) * np.cos(b)); B.append((float(np.hypot(s, float(q['dec_deg']) - np.degrees(b))) * 60, q['catalogue_name'], q['exposure'], m))
B.sort(); print('linked detections read', n, 'compared', len(B), '; nearest (arcmin):', [(round(b[0], 1), *b[1:]) for b in B[:6]])
mj = np.array([57642., 58376.206, 59178.09]); r, d, _ = orb.seen(X, V, *orb.geo(mj + 2400000.5)); R = []; k = 0
def comp(name, el):
    global k
    if any(not np.isfinite(v) for v in el.values()) or el['e'] >= 1 or el['a'] <= 0: return
    a, b, D_ = arch.ephem(el, mj); k += 1; R.append((*[float(np.hypot(((a[i] - r[0, i] + 180) % 360 - 180) * np.cos(np.radians(d[0, i])), b[i] - d[0, i])) for i in range(len(mj))], name, round(el['a'], 1), round(el['i'], 2), round(el['node'], 2)))
for o in json.load(gzip.open('/tmp/claude-0/s/970468422952/scratchpad/supp.json.gz')):
    if o['M'] is not None and o['epoch']: comp(o['name'], dict(epoch=o['epoch'] - 2400000.5, a=o['a'], e=o['e'], i=o['i'], node=o['node'], peri=o['peri'], M=o['M']))
t = 0
for o in csv.DictReader(open('/home/user/mlog/ext2/Table_S1_catalogue.csv')):
    t += 1
    if o['epoch_mjd_tdb'] and o['mean_anomaly_deg']: comp(o['catalogue_name'], dict(epoch=float(o['epoch_mjd_tdb']), a=float(o['a_au']), e=float(o['e']), i=float(o['i_deg']), node=float(o['node_deg']), peri=float(o['argp_deg']), M=float(o['mean_anomaly_deg'])))
R.sort(key=lambda q: max(q[:3])); print('orbits compared by place', k, '(rows of the second table:', t, '); nearest (deg on', mj.tolist(), '):', [tuple(np.round(q[:3], 1)) + q[3:] for q in R[:5]])
el = orb.elements(X, V); print('own', {a: round(float(b[0]), 4) for a, b in el.items()}); L = []
for o in csv.DictReader(open('/home/user/mlog/ext2/Table_S1_catalogue.csv')):
    try: i, nn, a = float(o['i_deg']), float(o['node_deg']), float(o['a_au'])
    except ValueError: continue
    i0, n0 = np.radians(el['i'][0]), np.radians(el['node'][0]); i, nn = np.radians(i), np.radians(nn); L.append((float(np.degrees(np.arccos(np.clip(np.cos(i) * np.cos(i0) + np.sin(i) * np.sin(i0) * np.cos(nn - n0), -1, 1)))), o['catalogue_name'], a, float(o['e'] or 'nan')))
L.sort(); print('nearest planes in the second table (deg):', [(round(q[0], 2), *q[1:]) for q in L[:5]])
