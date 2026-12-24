"""Standard blind peak list of a later sector with planted objects, cuts and local S/N as in the survey: python -m three.blind SEC"""
import sys, json, numpy as np
from search import report
from three.plant import FIELDS, name
f = [f for f in FIELDS if f[0] == int(sys.argv[1])][0]; R = report.summary(name(f), 'slow', '_inj', zmin=6.0, known=False); json.dump(R['fwd'], open(f'data/blindfull_s{f[0]:04d}.json', 'w'), default=float); json.dump([{k: h[k] for k in ('x', 'y', 'vx', 'vy', 'z', 'good')} for h in R['fwd']], open(f'results/three/blind_s{f[0]:04d}.json', 'w'), default=float); print('good', sum(h['good'] for h in R['fwd']), 'of', len(R['fwd']))
