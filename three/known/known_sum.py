"""Known answers, part 2: how many tracklets of each object the position screen gives back outside the season used. known_sum.py KT_ORB.json KT_POS.json UNN.npz CMT.npz OUT.json"""
import sys, json, numpy as np, screen_pos as sp
O, R = (json.load(open(f)) for f in sys.argv[1:3]); out = {}
for k, o in O.items():
    f = sys.argv[4] if k[0] == 'C' else sys.argv[3]; nm = 'cmt' if k[0] == 'C' else 'unn'; z = np.load(f); K = np.char.strip(np.ascontiguousarray(z['key'][z['s']]).view('S12').ravel()); j = z['jd'][z['s']]; m = (np.char.find(K, o['packed'].encode()) >= 0) & (j > sp.T0); S = sp.prep(o)[3]; weak = S[((j[m] - sp.T0) / 2).astype(int)] >= 1; x = [r for r in R[k]['lists'][nm]['kept'] if o['packed'] in r['key']]; out[k] = dict(tracklets=int(m.sum()), found=len(x), not_testable_dates=int(weak.sum()), years=[round(float(2000 + (v - 2451545) / 365.25), 1) for v in (j[m].min(), j[m].max())], other_names_kept=len({r['key'] for q in R[k]['lists'].values() for r in q['kept']} - {r['key'] for r in x})); print(k, out[k])
print('all', sum(v['found'] for v in out.values()), 'of', sum(v['tracklets'] for v in out.values())); json.dump(out, open(sys.argv[5], 'w'), indent=0)
