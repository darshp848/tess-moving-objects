"""Tracklets of a known object that the screen did not keep, and why. known_missed.py KT.json KT_OUT.json UNN.npz CMT.npz"""
import sys, json, numpy as np, screen_pos as sp
o, r = (json.load(open(f)) for f in sys.argv[1:3]); L = [sp.load(f) for f in sys.argv[3:5]]
for n in ('2005 BW49', 'C/2014 UN271'):
    l = L[n[0] == 'C']; K = np.ascontiguousarray(l['key'][l['s']]).view('S12').ravel(); X, t0, U, S = sp.prep(o[n]); have = {(x['jd'], x['stn']) for q in r[n]['lists'].values() for x in q['kept']}
    for i in np.flatnonzero(np.char.find(K, o[n]['packed'].encode()) >= 0):
        s = S[l['k'][i]]; ok, x = sp.exact(l, i, X, t0, s, 0, 0)
        if (x['jd'], x['stn']) not in have: print(n, x['date'], x['stn'], 'n', x['n'], 'sep', x['sep'], 'S', x['S'], 'motion', x['dv'], '/', x['v'], 'span h', x['span_h'], 'S over 1 deg' if s >= 1 else '')
