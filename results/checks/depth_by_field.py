"""Depth figure of every survey field (search/depth.py) and galactic latitude; the four fields with injections as anchors."""
import json, numpy as np, search.collect as c
from search import known
from astropy.coordinates import SkyCoord
rows = []; seen = set()
for b, f, r in c.files():
    k = (r['sector'], r['cam'], r['ccd'], r['mode'])
    if k in seen: continue
    seen.add(k)
    try: w = known.wcs_of(known.field(*k[:3])); ra, de = w.all_pix2world([[1024, 1024]], 0)[0]; g = SkyCoord(ra, de, unit='deg').galactic; lat = round(float(g.b.deg), 1); lon = round(float(g.l.deg), 1)
    except Exception: lat = lon = None
    d = r['depth']; rows.append([*k, f.split('/')[1], lat, lon, d.get('sn'), {q: v for q, v in d.items() if q not in ('sn',)} if k[:3] in ((22, 1, 4), (39, 1, 3)) else None])
json.dump(rows, open('results/checks/depth_by_field.json', 'w')); 
for r in rows:
    if r[:3] in ([22, 1, 4], [39, 1, 3], [23, 1, 2], [19, 1, 2]): print(r)
print(len(rows))
# 50% limit from the depth figure: V50 = 20.5 + 2.5 log10(median S/N / k), k from the four injection fields
A = {'fast': {(19, 1, 2): 21.98, (22, 1, 4): 22.03, (23, 1, 2): 22.15, (39, 1, 3): 21.16}, 'slow': {(19, 1, 2): 21.67, (22, 1, 4): 21.59, (23, 1, 2): 21.84, (39, 1, 3): 20.62}}
out = {}
for m in A:
    q = {tuple(r[:3]): r for r in rows if r[3] == m and r[7]}; k = np.array([q[j][7][2] / 10**(.4 * (v - 20.5)) for j, v in A[m].items()]); K = float(np.exp(np.log(k).mean())); v = {j: 20.5 + 2.5 * np.log10(r[7][2] / K) for j, r in q.items() if r[4] not in ('part-epoch2',)}
    x = np.array(list(v.values())); out[m] = dict(k=k.round(2).tolist(), K=round(K, 2), scatter_mag=round(float(2.5 * np.log10(k).std()), 2), fields=len(x), V50_percentiles_0_10_25_50_75_90_100=np.percentile(x, [0, 10, 25, 50, 75, 90, 100]).round(2).tolist(), shallowest=[[*j, round(float(u), 2), q[j][5]] for j, u in sorted(v.items(), key=lambda p: p[1])[:14]]); print(m, json.dumps(out[m]))
json.dump(out, open('results/checks/depth_by_field_summary.json', 'w'), indent=0)
