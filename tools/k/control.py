"""Chance rate of the desk's classes: the same peaks with the same motion, moved 300 px in x and 200 px in y.

  python tools/k/control.py KNOWN_DATADIR      -> results/known-desk/control.json and a printed summary
"""
import json, sys, collections
from desk import *

if __name__ == '__main__':
    peaks, _ = collect(); K = Known(sys.argv[1]); f = OUT / 'control.json'; done = json.loads(f.read_text()) if f.exists() else {}
    todo = [(a, m, h) for (a, m), L in peaks.items() for h in L if h.get('good')]
    for n, (a, m, h) in enumerate(todo):
        k = key(a, m, h)
        if k in done: continue
        g = dict(h, x=(h['x'] + 300) % 2048, y=(h['y'] + 200) % 2048)
        for q in ('tx', 'ty'): g.pop(q, None)
        try: c = check(K, a, m, g)
        except Exception as e: print('ERR', k, e); continue
        b = c['cands'][0] if c['cands'] else None
        done[k] = dict(sure=b['sure'] if b else 'none', cls=b['cls'] if b else '', name=b['name'] if b else '', d=b['d'] if b else None, how=b['how'] if b else '')
        if n % 20 == 0: f.write_text(json.dumps(done)); print(n, len(todo), flush=True)
    f.write_text(json.dumps(done))
    V = list(done.values()); print('CONTROL n', len(V), dict(collections.Counter(v['sure'] for v in V)))
    print(dict(collections.Counter((v['sure'], v['cls'], 'path only' if 'path only' in v['how'] else '') for v in V)))
