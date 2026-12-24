"""Chance control: the S95 track against S106 fast forward peaks moved together by a random step (wrapped on the CCD). Counts LINK verdicts per trial."""
import sys, numpy as np, copy, json
a = sys.argv[1:]; sys.argv = ['x']
import third, lite
from lite import link
t0 = third.track(a[0], a[1], float(a[2]), float(a[3])); J = lite.collect()['s0106_1_2', 'fast']['json']; lo, hi, zmin, N = map(float, a[4:8]); rng = np.random.default_rng(5)
P = [h for h in J['peaks']['fwd'] if h['good'] and h['z'] >= zmin and lo <= np.hypot(h['vx'], h['vy']) <= hi]; print(len(P), 'peaks', flush=True); n = []; X = [(h['x'], h['y']) for h in P]
def run(sx, sy):
    k = 0
    for h, (x, y) in zip(P, X): h['x'], h['y'] = (x + sx) % 2048, (y + sy) % 2048
    for h in P:
        try: q = link.fit(sorted([t0, third.track('s0106_1_2', 'fast', h['x'], h['y'])], key=lambda t: t['line']['start']))
        except Exception as e: continue
        if link.verdict(q) == 'LINK': k += 1; out.append((round(h['z'], 1), round(q['chi2'], 1), round(q['r'], 1)))
    return k
out = []; print('true', run(0, 0), out, flush=True)
for i in range(int(N)): out.clear(); n.append(run(*rng.uniform(200, 1848, 2))); print(i, n[-1], out, flush=True)
print('mean links per trial', np.mean(n), 'trials with one or more', np.mean(np.array(n) > 0))
