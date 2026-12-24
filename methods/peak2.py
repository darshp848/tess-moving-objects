"""Peak 2: S19 1-2 + S73 1-4 -> orbit -> places in other sectors; 'test' runs the forced stack in S59 1-1 (fast range)."""
import search, json, sys, numpy as np
from methods import forced, forced_test as ft, linkall
from search import stack, known
import link
A = json.load(open('results/part-gates/s0019_1_2.json')); B = json.load(open('methods/fields/s0073_1_4_fast.json')); near = lambda r, x, y: min(r['peaks']['fwd'], key=lambda h: np.hypot(h['x'] - x, h['y'] - y))
def pairof(x, y, x2, y2, sg, r2=B): return forced.pair([forced.track(linkall.field(A), near(A, x, y), sg), forced.track(linkall.field(r2), near(r2, x2, y2), sg)])
if __name__ == '__main__':
    for h in (near(A, 848, 803), near(B, 418, 1790)): print({k: (np.round(h[k], 3).tolist()) for k in ('x', 'y', 'vx', 'vy', 'delta', 'z', 'seg')}, h.get('rough'))
    for sg in ((4., .6), (6., 1.)):
        P = pairof(848, 803, 418, 1790, sg); f = P['fit']; print(sg, P['verdict'], {k: round(f[k], 3) for k in ('chi2', 'dof', 'prob', 'a', 'e', 'i', 'q', 'r', 'sigma_r')}, len(P['orbits']))
    if len(sys.argv) < 2:
        for s in (44, 45, 46, 59, 60, 72, 73, 86):
            for c in (1, 2):
                for k in (1, 2, 3, 4):
                    F = ft.field(s, c, k)
                    try: Q = forced.paths(F, P)
                    except ValueError: continue          # behind the chip
                    m = Q[:, len(F.t) // 2]; on = ((Q > 0) & (Q < 2047)).all(2).mean()
                    if on > .1: print('S', s, c, k, 'mid', np.median(m, 0).round(0), '95%', np.percentile(m, [2.5, 97.5], 0).round(0).tolist(), 'on chip', round(float(on), 2), 'px/day', round(float(np.hypot(*(Q[0, -1] - Q[0, 0])) / (F.t[-1] - F.t[0])), 2))
    else:
        G = stack.Field('data/s0059_1_1', 'fast')
        for nm, X in (('PEAK 2', (848, 803, 418, 1790)),):
            for sg in ((4., .6), (6., 1.)):
                P = pairof(*X, sg); print(nm, sg, forced.run(G, P)); Q = forced.paths(G, P); u = forced.unit(G, Q); z, w = forced.zval(G, Q, u); k = z.argmax(); a, b, _ = stack.score(G, Q[k:k + 1, :, 0], Q[k:k + 1, :, 1]); print('   weight', round(float(w[k])), 'segments', (a[0] / np.sqrt(np.maximum(b[0], 1e-3)) / u[1]).round(1), b[0].round(0)); print(np.array([[forced.zval(G, Q[k:k + 1] + [dx, dy], u)[0][0] for dx in range(-6, 7)] for dy in range(-6, 7)]).round(1))
