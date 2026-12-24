"""Known objects treated as unknown: two blind peaks -> one orbit -> forced stack in a third sector."""
import search, json, sys, time, numpy as np
from pathlib import Path
from search import known, stack
from methods import forced
RES = {(19, 1, 4): 'results/part-gates/s0019_1_4_slow.json', (59, 1, 4): 'results/part-epoch2/s0059_1_4_slow.json'}


def field(s, c, k):
    f = Path(f'data/s{s:04}_{c}_{k}/t_slow.json')
    if f.exists(): F = forced.Small(s, c, k, json.load(open(f)))
    else:
        h = known.field(s, c, k); F = forced.Small(s, c, k, np.linspace(h['t0'] + .06, h['t1'] - .06, 200))
    if (s, c, k) in RES: F.tref = json.load(open(RES[s, c, k])).get('tref', F.tref)
    return F


def hits(s, c, k):
    if (s, c, k) in RES: return [h for h in json.load(open(RES[s, c, k]))['peaks']['fwd'] if h['good']]
    from search import report; d = f'data/s{s:04}_{c}_{k}'; F = stack.Field(d, 'slow'); return [h for h in report.dedupe(F, json.load(open(d + '/peaks_slow_fwd.json')), 1, 6.5) if h['good']]


def peak(j, x, y):
    h = min(hits(*j), key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); return h if np.hypot(h['x'] - x, h['y'] - y) < 12 else None


CASES = [('2010 WD81', (19, 1, 4, 386, 1734), (59, 1, 4, 968, 1431), (73, 1, 3, 1515, 1435)), ('2010 WD81', (19, 1, 4, 386, 1734), (73, 1, 3, 1515, 1435), (59, 1, 4, 968, 1431)),
         ('2007 XV50', (59, 1, 4, 490, 646), (73, 1, 3, 1026, 749), (86, 1, 4, 1705, 779)), ('2007 XV50', (73, 1, 3, 1026, 749), (86, 1, 4, 1705, 779), (59, 1, 4, 490, 646)), ('2007 XV50', (59, 1, 4, 490, 646), (86, 1, 4, 1705, 779), (73, 1, 3, 1026, 749)),
         ('2018 PO175', (59, 1, 4, 138, 1649), (86, 1, 4, 1458, 1594), (73, 1, 3, 795, 1666)), ('2019 BX15', (59, 1, 4, 727, 1646), (73, 1, 3, 1351, 1649), (86, 1, 4, 1984, 1628)), ('2019 BX15', (59, 1, 4, 727, 1646), (86, 1, 4, 1984, 1628), (73, 1, 3, 1351, 1649)),
         ('2003 VS2', (19, 1, 4, 685, 710), (59, 1, 4, 1773, 230), (73, 1, 4, 179, 183))]


def main():
    for n, a, b, c in CASES:
        try: ha, hb = peak(a[:3], *a[3:]), peak(b[:3], *b[3:])
        except FileNotFoundError: continue
        if ha is None or hb is None: print(n, 'no blind peak in', a[:3] if ha is None else b[:3]); continue
        P = forced.pair([forced.track(field(*a[:3]), ha), forced.track(field(*b[:3]), hb)]); f = P['fit']; print(n, P['verdict'], 'prob %.3f a %.1f e %.2f i %.1f r %.1f' % tuple(f[k] for k in ('prob', 'a', 'e', 'i', 'r')), 'orbits', len(P['orbits']), 'peak z', round(ha['z'], 1), round(hb['z'], 1))
        F = field(*c[:3]); Q = forced.paths(F, P); m = Q[:, len(F.t) // 2]; print('   predicted in', c[:3], m[0].round(1), 'spread 95%', (np.percentile(m, 97.5, 0) - np.percentile(m, 2.5, 0)).round(1), 'JPL about', c[3:])
        d = Path(f'data/s{c[0]:04}_{c[1]}_{c[2]}')
        if (d / 'peaks_slow_fwd.json').exists():
            G = stack.Field(d, 'slow'); T = [o for o in known.load_known(*c[:3]) if n in o['name']][0]; tr = np.array(T['track'], float); q = np.stack([np.interp(G.t, tr[:, 0], tr[:, i]) for i in (1, 2)], 1); print('   forced:', forced.run(G, P, truth=q), flush=True)


if __name__ == '__main__': main()
