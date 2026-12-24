"""Joint orbit fit of the S12 1-4 fast peak (529, 703) with the S39 1-1 peaks in the box, and a chance count.
Uses worker C's from_peak.py and link.py unchanged. Chance: other forward peaks and reversed peaks of S39 1-1 (velocity turned round)."""
import json, sys, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/tools/c'); sys.path.insert(0, '/home/user/run')
import link, from_peak as fp
def tracks(f, n='fwd'):
    F = fp.Small(f'/home/user/run/data/small/{f}', 'fast'); G = json.load(open(f'/home/user/run/results/part-a/{f}.json'))['peaks'][n]; out = []
    good = [(h['x'], h['y']) for h in G if h['good']]
    for t in json.load(open(f'/home/user/run/data/small/{f}/peaks_fast_{n}.json')).values():
        for h in t['hits']:
            if any(abs(h['x'] - a) < .3 and abs(h['y'] - b) < .3 for a, b in good):
                try: out.append((h, fp.convert(F, h)))
                except ValueError as e: print('skip', e)
    return out
A = [q for q in tracks('s0012_1_4') if abs(q[0]['x'] - 529.3) < 1 and abs(q[0]['y'] - 703.4) < 1][0]; B = tracks('s0039_1_1'); print(len(B), 'forward peaks')
print('first', A[1]); S = []
for h, t in B:
    f = link.fit([A[1], t]); v = link.verdict(f); S.append((h['x'], h['y'], h['z'], v)); near = abs(h['x'] - 1606.6) < 1 and abs(h['y'] - 840.3) < 1
    if near: print('PAIR', {k: h[k] for k in ('x', 'y', 'vx', 'vy', 'delta', 'z', 'seg')}, '\n', t, '\nfit', {k: (np.round(x, 4).tolist() if isinstance(x, np.ndarray) else x) for k, x in f.items() if np.size(x) < 20} if isinstance(f, dict) else f, '\nverdict', v)
print('all forward peaks that link:'); [print('  ', s) for s in S if 'LINK' in str(s[3]) and 'NO' not in str(s[3]).upper().replace('NOT', 'NO')]
