"""The MJD of the CADC list is the middle of the exposure; half an exposure had been added again. Correct the times in targets.json and ground.json from the start times of the viewer lists."""
import json, os; D = '/home/user/pairA_data/'; T = json.load(open(D + 'targets.json')); J = {}; mx = 0
S = {r['image'][:17]: r for r in json.load(open(D + 'lists/ssois.json')) if r['archive'] == 'decam'}
for t in T:
    f = D + f"lists/set_{t['key']}.json"; mid = S[t['key']]['mjd']
    if os.path.exists(f): v = [x for x in json.load(open(f)) if x['key'] == t['key']][0]; m2 = v['mjd'] + v['exptime'] / 2 / 86400; mx = max(mx, abs(m2 - mid) * 86400); mid = m2
    t['jd'] = mid + 2400000.5; J[t['key']] = t['jd']
json.dump(T, open(D + 'targets.json', 'w'), indent=1); G = json.load(open(D + 'ground.json')); o = [(J[g['key']] - g['jd']) * 86400 for g in G]
for g in G: g['jd'] = J[g['key']]
json.dump(G, open(D + 'ground.json', 'w'), indent=1); print('largest difference between the two lists %.1f s; change of the times (s):' % mx, [round(v) for v in o])
