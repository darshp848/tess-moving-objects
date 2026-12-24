import search, json, numpy as np
from methods import forced, forced_test as ft
from search import stack, known
O = json.load(open('methods/fields/s0073_1_3_slow.json')); F73 = ft.field(73, 1, 3); F73.tref = O['tref']; F19 = ft.field(19, 1, 4); G = stack.Field('data/s0059_1_4', 'slow')
near = lambda L, x, y: min(L, key=lambda h: np.hypot(h['x'] - x, h['y'] - y))
S19 = ft.hits(19, 1, 4)
for name, a, b in (('PEAK 4', near(S19, 72, 1900), near(O['peaks']['fwd'], 1918, 1537)), ('2010 WD81', near(S19, 386, 1734), near(O['peaks']['fwd'], 1516, 1436))):
    for sg in ((4., .6), (6., 1.)):
        P = forced.pair([forced.track(F19, a, sg), forced.track(F73, b, sg)]); tr = None
        for o in known.load_known(59, 1, 4):
            if name in o['name']: t = np.array(o['track'], float); tr = np.stack([np.interp(G.t, t[:, 0], t[:, i]) for i in (1, 2)], 1)
        r = forced.run(G, P, truth=tr); Q = forced.paths(G, P); u = forced.unit(G, Q); z, w = forced.zval(G, Q, u); k = z.argmax(); a8 = stack.score(G, Q[k:k + 1, :, 0], Q[k:k + 1, :, 1]); print(name, sg, r, 'weight %.0f of %.0f' % (w[k], np.median(stack.score(G, *(np.random.default_rng(0).uniform(100, 1900, (2, 400, 1)) + (Q[k] - Q[k].mean(0)).T[:, None]))[1].sum(1))))
        print('   segments', (a8[0][0] / np.sqrt(np.maximum(a8[1][0], 1e-3)) / u[1]).round(2), 'weights', a8[1][0].round(1)); 
    # neighbourhood map around the best path
    M = np.array([[forced.zval(G, Q[k:k + 1] + [dx, dy], u)[0][0] for dx in range(-6, 7)] for dy in range(-6, 7)]); print(M.round(1))
    ref = np.load('data/s0059_1_4/ref.npy', mmap_mode='r'); x0, x1, y0, y1 = int(Q[k][:, 0].min()) - 3, int(Q[k][:, 0].max()) + 4, int(Q[k][:, 1].min()) - 3, int(Q[k][:, 1].max()) + 4; c = np.array(ref[y0:y1, x0:x1]); print('   star light on the path, e/s: median %.0f, largest %.0f; whole chip median %.0f' % (np.median(c), c.max(), np.median(ref[::16, ::16])))
