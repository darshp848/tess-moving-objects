"""python -m speed.records A.json B.json : peaks z >= 6.5 of two record files (all, and those that pass the cuts)."""
import json, sys, numpy as np
from speed.compare import match
A, B = [json.load(open(f)) for f in sys.argv[1:3]]; print(A['seconds'], B['seconds'], 'depth', A['depth']['sn'], B['depth']['sn'])
for n in ('fwd', 'rev'):
    for lab, k in (('all', lambda h: True), ('pass cuts', lambda h: h['good'])):
        a, b = [[h for h in X['peaks'][n] if k(h)] for X in (A, B)]; m = match(a, b); bad = (m > [.1, .5, .1]).any(1); m2 = match(b, a); print(n, lab, len(a), len(b), 'not matched', int(bad.sum()), int((m2 > [.1, .5, .1]).any(1).sum()), 'largest dz, dpos, dv', m[~bad].max(0).round(4) if (~bad).any() else '')
