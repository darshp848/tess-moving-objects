"""F1 again with the repaired orbit cloud: sources of the whole chips inside the repaired region, pairs of nights that fit, and how much of the repaired cloud lay
inside the region searched before (chi2 under 16 in the old cloud, radial speed centred on TESS)."""
import sys, os, json, itertools, numpy as np, cloud, orbfit, decam
W = os.environ['OPEN_WORK']
class Old(cloud.M): pass
def oldcloud(no):
    s = open(cloud.__file__).read().replace('(rng.uniform(-1, 1, len(d)) * ve * 1.02 - m.V0 @ m.n) / d', 'rng.uniform(-1, 1, len(d)) * ve * 1.02 / d'); import types; m = types.ModuleType('oldc'); m.__file__ = cloud.__file__; exec(compile(s, 'oldc', 'exec'), m.__dict__); return m.Cloud(no, n=3000, span=80)
for no in sys.argv[1:]:
    J = json.load(open(f'{W}/dec/{no}.json')); Q = {q['image'].split('/')[-1]: q for q in json.load(open(W + '/ccds.json'))[no]}; C = cloud.Cloud(no, n=5000, span=80); o = oldcloud(no); print('==', no, J['name']); N = []
    for e in J['exposures']:
        q = Q[e['image']]; m = q['mjd'] + q['exptime'] / 172800; A, D = C.places(m, 'decam'); a, d = o.places(m, 'decam'); ins = (decam.inside(A, D, a, d)[0] < 16).mean(); s = np.array([x for f in e.get('field', []) for x in f['src']]).reshape(-1, 4); k = decam.inside(s[:, 0], s[:, 1], A, D)[0] < 16 if len(s) else []; P = s[k] if len(s) else s
        print('  %+.1f %s searched share of the repaired cloud %.3f; planted(0.7) %s; passing sources in the repaired region %d (old %d)' % (e['day'], e['filt'], ins, e['recovered'].get('0.7'), len(P), len(e['pass']))); N.append([(m, p[0], p[1], .2, 'decam', p) for p in P])
    n = 0
    for i, j in itertools.combinations(range(len(N)), 2):
        if not N[i] or not N[j] or abs(N[i][0][0] - N[j][0][0]) < .5: continue
        X = []
        for t in (i, j): r, d = C.places(N[t][0][0], 'decam'); r0, d0 = np.median(np.unwrap(r, period=360)), np.median(d); c = np.cos(np.radians(d0)); f = lambda r, d: np.c_[((np.asarray(r) - r0 + 180) % 360 - 180) * c, np.asarray(d) - d0] * 3600; X.append((f(r, d), f([x[1] for x in N[t]], [x[2] for x in N[t]])))
        Z = np.hstack([X[0][0], X[1][0]]); V = np.linalg.inv(np.cov(Z.T) + np.eye(4) * .3); mu = Z.mean(0)
        for x, u in enumerate(X[0][1]):
            for y, v in enumerate(X[1][1]):
                g = np.r_[u, v] - mu
                if g @ V @ g < 20:
                    h = orbfit.fit(C, [N[i][x][:5], N[j][y][:5]])
                    if h['prob'] > .01: n += 1; n < 6 and print('     pair', J['exposures'][i]['day'], N[i][x][5].tolist(), J['exposures'][j]['day'], N[j][y][5].tolist(), 'chi2 %.1f' % h['chi'], {z: h['el'][z] for z in 'aeir'})
        if n > 60: break
    print('  pairs that fit:', n, flush=True)
