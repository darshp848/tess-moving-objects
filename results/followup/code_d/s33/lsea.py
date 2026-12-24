"""ZTF list (IRSA) for the days given, without pixels.  lsea.py ORBIT NAME d0 d1 [d0 d1]"""
import run, sys, json, pickle
from zs import D0, f
a = sys.argv[1:]; h, S = pickle.load(open(D0 / a[0], 'rb')); d = [float(x) for x in a[2:]]; C = f.Cloud(S, 1500, min(d) - 30, max(d) + 30); L = []
for p, q in zip(d[::2], d[1::2]): l, bad = f.ztf_years(C, first=p, last=q); L += [r for r in l if p <= r['day'] <= q]; print(p, q, len(l), 'no answer', bad, flush=True)
json.dump(L, open(D0 / f'list_{a[1]}.json', 'w')); import collections; print(len(L), sorted(collections.Counter(int(r['day'] // 5 * 5) for r in L if r['maglim'] > 19.8).items()))
