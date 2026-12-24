"""Same false-alarm rate: the night test (version 2) against chi-square alone with its limit moved. python tools/splits_compare.py OUT.json ..."""
import json, sys, numpy as np
for f in sys.argv[1:]:
    C = json.load(open(f))['cases']; T = [c for c in C if c['kind'] == 'true']; W = [c for c in C if c['kind'] == 'wrong']; n = sum(bool(c['flags']) for c in T); t = sorted(c['chi_p'] for c in T); lim = t[n] if n < len(t) else 1
    print(f, f'{n} of {len(T)} true arcs flagged by version 2; chi-square limit with the same count: chance under {lim:.2g}')
    for lo, hi in ((.5, 1), (1, 2), (2, 3), (3, 30.1)): L = [c for c in W if lo <= c['r'] < hi]; print(f'  {lo}-{hi} arcsec off, {len(L)} arcs: night test {sum(bool(c["flags"]) for c in L)}, chi-square {sum(c["chi_p"] < lim for c in L)}')
    print('  flagged true arcs:', [(c['obj'], c['suspect']) for c in T if c['flags']])
