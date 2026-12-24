"""Score the TESSCut-style program: found if its single best peak lies within 3 px and 0.35 px/day of the fake (place compared at its own mid time)."""
import json, sys, numpy as np
sys.path.insert(0, '/opt/b/ours'); sys.path.insert(0, '/home/user/tess-moving-objects/bench/search')
import compare as C
from search import inject
out = {}
for n in ('s0010_1_4', 's0013_1_3'):
    q = json.load(open(f'ts/{n}_out.json')); F = {f'f{f["id"]:03d}': f for f in json.load(open(f'/opt/b/data/{n}/fakes.json'))['fakes']}; R = C.region(n); O = C.ours(n, R)['fwd']; rows = []; ev = []
    for o in q['out']:
        r = o['r']; J = np.array(o['J']); v = np.linalg.solve(J, [r['bestVra'], r['bestVdec']]); x, y = o['cx'] - 9 + r['peakX'], o['cy'] - 9 + r['peakY']
        if o['name'][0] == 'e': ev.append((r['bestSnr'], r['passedSplitHalf'])); continue
        f = F[o['name']]; s = J @ [f['vx'], f['vy']]; p = np.array(f['path']); tm = r['midEpochJd'] - 2457000; fx, fy = np.interp(tm, p[:, 0], p[:, 1]), np.interp(tm, p[:, 0], p[:, 2])
        ing = -3.475 <= s[0] <= -.775 and -1.125 <= s[1] <= .525; hit = np.hypot(x - fx, y - fy) < 3 and np.hypot(*(v - [f['vx'], f['vy']])) < .35
        rows.append(dict(id=f['id'], V=f['V'], rate=f['rate'], in_grid=bool(ing), hit=bool(hit), snr=r['bestSnr'], passed=r['passedSplitHalf'], ours=float(inject.match([f], {'a': dict(hits=O)}, 'slow', 0.)[0])))
    es = np.array([e[0] for e in ev]); T = {}
    for V in C.VS:
        g = [r for r in rows if r['V'] == V]; k = [r for r in g if r['in_grid']]
        T[str(V)] = dict(n=len(g), n_in_grid=len(k), hit_any=sum(r['hit'] for r in k), hit_passed=sum(r['hit'] and r['passed'] for r in k), hit_over_empty99=sum(r['hit'] and r['snr'] > np.percentile(es, 99) for r in k), ours_7_5=sum(r['ours'] >= 7.5 for r in k), hit_any_all=sum(r['hit'] for r in g))
    out[n] = dict(table=T, empty=dict(n=len(ev), passed=sum(bool(e[1]) for e in ev), snr_median=float(np.median(es)), snr_99=float(np.percentile(es, 99)), snr_max=float(es.max())), cpu_s=q['cpu'], n_cutouts=len(q['out']), rss_mb=q['rss_mb'], slowest_hit=min([r['rate'] for r in rows if r['hit']], default=None))
json.dump(out, open('ts_result.json', 'w'), indent=1, default=float); print(json.dumps(out, default=float))
