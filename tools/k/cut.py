"""Check the peaks the workers' cuts rejected, into their own cache (checks_cut.json), beside the normal rounds.

  python tools/k/cut.py KNOWN_DATADIR
"""
import json, sys, time
from desk import *

if __name__ == '__main__':
    K = Known(sys.argv[1]); cf = OUT / 'checks_cut.json'; done = json.loads(cf.read_text()) if cf.exists() else {}
    fast = len(sys.argv) > 2
    if fast:        # only MATCH and NEAR (and crossers): weak entries from poor or reported orbits are as common by chance
        K.weak = lambda tr, p, seen: []; K.planets = lambda tr: []
    main_ = json.loads((OUT / 'checks.json').read_text())
    peaks, _ = collect(); last = t0 = time.time(); n = 0
    todo = [(f, m, h) for (f, m), L in peaks.items() for h in L if not h.get('good')]
    todo.sort(key=lambda a: -a[2]['z'])
    for f, m, h in todo:
        k = key(f, m, h)
        if k in done or k in main_: continue
        if time.strftime('%H%M', time.gmtime()) >= '1848': break
        try:
            done[k] = dict(check(K, f, m, h), checked=now()); n += 1
            if fast: done[k]['notes'] = ['only MATCH and NEAR tested'] + done[k]['notes']
        except Exception as e: print('ERR', k, repr(e), flush=True)
        if time.time() - last > 30: last = time.time(); cf.write_text(json.dumps(done)); print(f'{last-t0:.0f}s new {n} of {len(todo)}', flush=True)
    cf.write_text(json.dumps(done)); print('CUT done', n, 'total', len(done), now())
