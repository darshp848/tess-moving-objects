import sys, json, numpy as np; sys.argv = ['x']
import third; from lite import link
S = [('s0028_1_1', 'slow', 526.5, 1089.4), ('s0068_1_2', 'slow', 629.8, 922.7), ('s0096_1_1', 'slow', 651.1, 732.9), ('s0106_1_2', 'slow', 692.99, 760.66)]; ts = [third.track(*a) for a in S]; q, D, P = third.cloud(ts, 300); import lite; F = lite.collect(); o = []
for a, t in zip(S, ts):
    L = lite.Lite(F[a[0], a[1]]['json'], a[1]); h = t['h']; T = L.tile(h); p = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; s = L.w.all_pix2world(p, 0); m = len(L.t) // 2; o.append(dict(line=t['line'], z=t['z'], tref=float(L.tref), t=(L.t + 2457000).tolist(), sky=s.tolist())); print(a, 'at BTJD %.3f' % L.t[m], s[m].round(4), 'line', t['line'])
json.dump(dict(tracks=o, t0=D.t0, fit={k: (v if not isinstance(v, np.ndarray) else v.tolist()) for k, v in q.items()}), open('/home/user/pairE_data/tracks4.json', 'w')); print({k: q[k] for k in ('chi2', 'prob', 'r', 'e', 'i')})
