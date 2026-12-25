"""How many of a known object's own tracklets outside the used dates the screen found. known_count.py KT.json KT_OUT.json UNN.npz CMT.npz"""
import sys, json, numpy as np
o, r = (json.load(open(f)) for f in sys.argv[1:3]); L = []
for f in sys.argv[3:5]: z = np.load(f); L.append((np.ascontiguousarray(z['key'][z['s']]).view('S12').ravel(), z['jd'][z['s']]))
for n in o:
    p = o[n]['packed']; K, jt = L[n[0] == 'C']; j = jt[np.char.find(K, p.encode()) >= 0]; a, b = o[n]['jd']; out = ((j < a - 1) | (j > b + 1)).sum(); kk = [x for l in r[n]['lists'].values() for x in l['kept']]; m = [x for x in kk if p in x['key'] and not a - 1 <= x['jd'] <= b + 1]
    print(n, '| own tracklets', len(j), '| outside the used dates', out, '| found again', len(m), '| largest distance', max([x['sep'] for x in m], default=0), 'at S', max([x['S'] for x in m], default=0), '| other names kept', sorted({x['key'] for x in kk if p not in x['key']})[:6])
