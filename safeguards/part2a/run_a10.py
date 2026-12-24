"""A10: worker B's own chain (branch survey-b, tools/b/arc.py) run again from its start values, then one night out for each window.
The orbits of a window are B's chain fitted to the images nearer to mid-sector only. run_a10.py chain | nights"""
import net, sys, os, json, time, pickle, numpy as np
sys.path.insert(0, net.W + 'svb'); import ztf_stack as Z; Z.get = net.get
import archives as A; A.UA.clear(); A.UA.update(net.UA)
g0 = A.get
def g1(*a, **k):
    with net.SEM: return g0(*a, **k)
A.get = g1
import arc, nights
assert 'svb' in arc.__file__ and 'svb' in Z.__file__
W = net.W + 'a10/'; os.makedirs(W, exist_ok=True)
if sys.argv[1] == 'chain':
    os.system(f'cd /home/user/tess-moving-objects && git show origin/survey-b:results/followup/s0017_1_4_1315_548_start.json > {W}start.json'); sys.argv = ['arc.py', W + 'start.json', W[:-1], '13', '25', '45']; arc.main(); sys.exit()
o = json.load(open(W + 'start.json')); P = arc.Path(o); out = json.load(open('a10.json')) if os.path.exists('a10.json') else {}; rng = np.random.default_rng(1); ph, rr = rng.uniform(0, 2 * np.pi, 300), rng.uniform(15, 60, 300); CTL = np.c_[rr * np.cos(ph), rr * np.sin(ph)]
PUB = {'13 to 25 d': (9.25, 35, 5.97), '25 to 45 d': (6.5, 61, 3.4), '0 to 13 d': (19.3, 201, None)}
def first():
    """The starting orbits of arc.main (same seed): they fix the centres of the cutouts of the first window."""
    g = np.random.default_rng(1); n = 60000; s = np.c_[g.normal(0, o['epos'], (n, 2)) + o.get('p0', [0, 0]), g.normal(0, 1, (n, 2)) * o['evel'] + [o['mura'], o['mudec']], np.log(g.uniform(o['dist'] * o.get('dlo', .6), o['dist'] * 1.6, n)), g.normal(0, 3e-3, n) / o['dist']]
    X, V, D = P.state(s); r = np.linalg.norm(X, axis=1); return s[(V * V).sum(1) < 1.9 * arc.GM / r]
def maps(rows, ch, inj=None):
    """arc.Images; inj = {image: (E, N, flux)}"""
    L0 = Z.load
    if inj: Z.load = lambda r, a, d, h: L0(r, a, d, h, (25 - 2.5 * np.log10(inj[r['image']][2]), np.array([inj[r['image']][:2]])))
    try: return arc.Images(rows, P, ch)
    finally: Z.load = L0
for name, lst, chn in [w for w in (('13 to 25 d', 'list_13_25', 'chain_13'), ('25 to 45 d', 'list_25_45', 'chain_25'), ('0 to 13 d', 'list_0_13', 'chain_13')) if len(sys.argv) < 3 or w[0] in sys.argv[2:]]:
    ch = pickle.load(open(W + chn + '.pkl', 'rb'))['chain']; rows = pickle.load(open(W + lst + '.pkl', 'rb')); I = maps(rows, ch if name != '0 to 13 d' else first()); q = ch[np.random.default_rng(2).choice(len(ch), 3000)]; x, y = I.xy(P, q); pub = PUB[name]; s = nights.Sum(I.psi, I.phi, x.T, y.T, I.t, ctl=CTL)
    r = s.out(); test = name != '0 to 13 d'; r.update(sum=name, searched='3000 orbits of the chain fitted to images nearer to mid-sector' if test else 'orbits fitted to these same images: a fit, not a test', published=dict(sn=pub[0], images=pub[1], displaced_max=pub[2]), dropped=I.lost); r['reproduced'] = abs(r['sn_full'] / pub[0] - 1) <= .1; r['verdict'] = ('Not reproduced' if not r['reproduced'] else nights.verdict(r, test)) if test else 'not a test (fit); numbers only'
    out[name] = r; print(json.dumps({a: v for a, v in r.items() if a not in ('per_night', 'displaced_all')}), flush=True); nights.save('a10.json', out); b = s.last[1]
    if test:
        d = np.argsort(r['displaced_all']); c = CTL[d[150]]; fl = r['flux']; r['planted'] = {}
        for lab in ('even, measured flux', 'even'):
            J = maps(I.rows, ch, {R['image']: (s.DX[i, b] + c[0], s.DY[i, b] + c[1], fl) for i, R in enumerate(I.rows)}); x2, y2 = J.xy(P, q); s2 = nights.Sum(J.psi, J.phi, x2.T, y2.T, J.t); sh = nights.share(s, s2, c, 0, b, fl); r['planted'][lab] = nights.planted(s2.out(c, controls=False), c, np.median(r['displaced_all']), sh, fl); fl = r['flux'] / sh
        print(json.dumps(r['planted']), flush=True); nights.save('a10.json', out)
