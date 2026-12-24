import sys, json, numpy as np; sys.path[:0] = ['/home/user/revp/tools/p']
import lite, ahead, link_all as A
from lite import link
def T(f, m, x, y):
    import glob
    p = [q for q in glob.glob(f'/home/user/tess-moving-objects/results/part-*/{f}' + ('_slow' if m == 'slow' else '') + '.json')][0]; J = json.load(open(p)); L = lite.Lite(J, m); h = min(J['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); t = L.track(h); t.update(h=h, delta=h['delta'], key=(f, m), V=A.vest(J, h)[0], known=None, n=0); return t
a = sys.argv[1:]; t = [T(a[i], a[i + 1], float(a[i + 2]), float(a[i + 3])) for i in range(0, len(a), 4)]
for q in t: print(q['key'], q['h']['x'], q['h']['y'], 'z', q['z'], 'delta', q['delta'], 'V', q['V'], {k: (round(v, 5) if isinstance(v, float) else v) for k, v in q['line'].items()})
q = link.fit(t); print({k: (np.round(v, 4).tolist() if not isinstance(v, (str, bool)) else v) for k, v in q.items() if k not in ('par', 'cov', 'res')}); print('verdict', link.verdict(q))
try: print('dmag', A.dmag(*t, q)); print('grade', A.grade(*t, q))
except Exception as e: print('grade failed', repr(e))
