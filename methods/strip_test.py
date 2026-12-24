import search, json, sys, time, numpy as np
from methods import forced, forced_test as ft, strip
from search import stack
t = time.time(); d = 'data/strip59'; from search import clean; clean.CFG['slow'].update(premask=0, grow=1.)
if __name__ == '__main__':
    strip.clean_strip(d, 'slow'); print('clean', round(time.time() - t), 's'); G = stack.Field(d, 'slow'); O = json.load(open('methods/fields/s0073_1_3_slow.json')); F73 = ft.field(73, 1, 3); F73.tref = O['tref']; F19 = ft.field(19, 1, 4); near = lambda L, x, y: min(L, key=lambda h: np.hypot(h['x'] - x, h['y'] - y)); S19 = ft.hits(19, 1, 4)
    def unit(F, Q, n=3000, seed=3):      # random places inside the strip only
        r = np.random.default_rng(seed); c = Q[r.integers(len(Q), size=n)]; c = c - c.mean(1, keepdims=True); c[..., 0] += r.uniform(60, 1988, (n, 1)); lo, hi = F.meta['blocks']; c[..., 1] += r.uniform(lo + 12, hi - 12, (n, 1)); a, w, z = stack.score(F, c[..., 0], c[..., 1]); z = z[w.sum(1) > .3 * len(F.t)]; m = np.median(z); return m, 1.4826 * np.median(abs(z - m))
    for name, a, b, full in (('PEAK 4', near(S19, 72, 1900), near(O['peaks']['fwd'], 1918, 1537), 5.26), ('2010 WD81', near(S19, 386, 1734), near(O['peaks']['fwd'], 1516, 1436), 14.11)):
        P = forced.pair([forced.track(F19, a), forced.track(F73, b)]); Q = forced.paths(G, P); z, w = forced.zval(G, Q, unit(G, Q)); k = z.argmax(); print(name, 'strip z', round(float(z[k]), 2), 'at', Q[k][len(G.t) // 2].round(1), 'full CCD', full, 'ratio', round(float(z[k] / full), 3))
    print('all', round(time.time() - t), 's')
