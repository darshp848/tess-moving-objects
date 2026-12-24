"""Peaks in a box with the first-sector peak: one orbit? And how many links by chance? python -m refloor.link_box NAME [NTRIAL]
Chance: every peak of the second list (forward, unmatched, z >= 6.5, and reversed with its velocity turned round) is put at random places of the searched rows
and keeps its speed; the number that lie in the widened box with the right speed and link, scaled to one list."""
import json, sys, numpy as np
sys.path[:0] = ['.', 'tools/p', 'tools/c']
import lite, link_all as A
from lite import link
from search import geom
def main(n, N=3000):
    f = f'results/part-refloor/{n}_slow_floor5.json'; R = json.load(open(f)); C = lite.collect(); out = []
    J = dict(R, peaks=R['lists']['5.0']['peaks'], depth={}); L2 = lite.Lite(J, 'slow'); y0, y1 = R['rows']
    for b in R['boxes']:
        if b['source'] == 'ground orbit': continue
        J1 = C[b['first'], 'slow']['json']; h1 = min(J1['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - b['first_xy'][0], h['y'] - b['first_xy'][1])); a = lite.Lite(J1, 'slow').track(h1)
        ok = lambda h, x, y: b['x'][0] - 15 < x < b['x'][1] + 15 and b['y'][0] - 15 < y < b['y'][1] + 15 and b['speed'][0] - .5 < np.hypot(h['vx'], h['vy']) < b['speed'][1] + .5
        def fit(h):
            t = L2.track(h); T = [a, t] if a['line']['start'] < t['line']['start'] else [t, a]; q = link.fit(T); return q, link.verdict(q)
        for h in J['peaks']['fwd']:
            if h['good'] and ok(h, h['x'], h['y']):
                q, v = fit(h); g = dict(who=b['who'], x=round(h['x'], 1), y=round(h['y'], 1), z=round(h['z'], 2), z0=round(h['z0'], 2), speed=round(float(np.hypot(h['vx'], h['vy'])), 2), delta1=round(h1['delta'], 1), delta2=round(h['delta'], 1), known=[k['name'] for k in h.get('known', [])], verdict=v, **{k: round(float(q[k]), 3) for k in ('chi2', 'prob', 'r', 'a', 'e', 'i', 'q')}); out.append(g); print(n, g, flush=True)
        # chance
        H = [h for h in J['peaks']['fwd'] if h['good'] and not h.get('known')]; rng = np.random.default_rng(3); inb = nl = 0; area = (b['x'][1] - b['x'][0] + 30) * (b['y'][1] - b['y'][0] + 30) / (2048 * (y1 - y0)); sp = [h for h in H if b['speed'][0] - .5 < np.hypot(h['vx'], h['vy']) < b['speed'][1] + .5]; k = 0
        for i in range(min(N, 40 * len(sp))):
            h = sp[i % len(sp)]; x, y = rng.uniform(b['x'][0] - 15, b['x'][1] + 15), rng.uniform(b['y'][0] - 15, b['y'][1] + 15); g = dict(h, x=x, y=y, ends=[[e[0] + x - h['x'], e[1] + y - h['y']] for e in h['ends']]); k += 1
            try: nl += fit(g)[1] == 'LINK'
            except Exception: pass
        c = dict(who=b['who'], box_share_of_area=round(area, 4), peaks_with_the_speed=len(sp), tried=k, linked=nl, expected_links=round(len(sp) * area * nl / max(k, 1), 4)); print(n, 'CHANCE', c, flush=True); out.append(dict(chance=c))
    R['links'] = out; json.dump(R, open(f, 'w'), default=float)
if __name__ == '__main__': [main(n) for n in sys.argv[1:]]
