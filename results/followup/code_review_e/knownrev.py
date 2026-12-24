"""Reviewer's known-object check with tool D's data files (MPCORB of 23 Dec 2026 + comets as integrated states; supp.json).
(1) by place in space: nearest catalogued bodies to my orbit at several dates (3-D distance and angle seen from the Sun);
(2) by elements against supp.json and against elements computed from the states near July 2019."""
import sys, json, numpy as np; sys.path.insert(0, '/root/work/rev'); import orb
z = np.load('/root/work/kd/objects.npz'); S = np.load('/root/work/kd/states.npy', mmap_mode='r'); tj = z['tj']; name = z['name']; far = np.flatnonzero((z['a'] > 5.5) | (z['a'] < 0) | (z['q'] * (1 + z['e']) / np.maximum(1 - z['e'], 1e-3) > 12)); print('catalogue bodies compared:', len(far), 'of', len(name))
SUP = json.load(open('/root/work/kd/supp.json'))
OBJ = {}
for k in ('p1', 'p2', 'p3'):
    F = json.load(open(f'/root/work/rev/fit13_{k}.json'))[k]; OBJ[k] = (np.array(F['Xj']), F['jd0'])
_q = json.load(open('/root/work/rev/s18_myorbit.json')); OBJ['s18'] = (np.array(_q['X']), _q['jd0'])
OBJ['z2'] = (np.array([-18.33218233717953, 41.469742891541785, 4.698145292554026, -0.0019278209635446544, -0.0008138361205891008, -0.0015545365585637248]), 2458503.629405514)
w = lambda d: (d + 180) % 360 - 180
def els(Y):
    """vector elements from heliocentric equatorial states (n,6)"""
    c, s_ = np.cos(orb.OBL), np.sin(orb.OBL); R = np.array([[1, 0, 0], [0, c, s_], [0, -s_, c]]); x = Y[:, :3] @ R.T; v = Y[:, 3:] @ R.T; r = np.linalg.norm(x, axis=1); h = np.cross(x, v); ev = np.cross(v, h) / orb.GMS - x / r[:, None]; e = np.linalg.norm(ev, axis=1); a = 1 / (2 / r - (v * v).sum(1) / orb.GMS)
    i = np.degrees(np.arccos(h[:, 2] / np.linalg.norm(h, axis=1))); node = np.degrees(np.arctan2(h[:, 0], -h[:, 1])) % 360; return a, e, i, node, r
for k in sys.argv[1:]:
    X, jd0 = OBJ[k]; T = orb.Traj(X, jd0, 2458300., 2461420.); print('=====', k, flush=True)
    idx = [int(np.argmin(abs(tj - t))) for t in (2458668.5, 2459400.5, 2460130.5, 2460860.5, 2461392.5)]
    for n in idx:
        sun = orb.body(10, tj[n]); p = T.pos(np.array([tj[n]]))[0, 0]; Y = np.array(S[n][far], float)
        # frame of the states: try heliocentric and barycentric, report the smaller distance
        best = None
        for lab, q in (('helio', p - sun), ('bary', p)):
            d = np.linalg.norm(Y[:, :3] - q, axis=1); o = np.argsort(d)[:3]
            if best is None or d[o[0]] < best[1][0]: best = (lab, d[o], o, q)
        lab, d, o, q = best; ang = [np.degrees(np.arccos(np.clip(Y[j, :3] @ q / np.linalg.norm(Y[j, :3]) / np.linalg.norm(q), -1, 1))) for j in o]
        print('  JD %.1f r %.2f au (%s frame): nearest' % (tj[n], np.linalg.norm(p - sun), lab), [(str(name[far[j]]), 'dist %.2f au' % dd, 'angle %.2f deg' % a_, 'a %.1f e %.2f U %s arc %s' % (z['a'][far[j]], z['e'][far[j]], z['U'][far[j]], z['arc'][far[j]])) for j, dd, a_ in zip(o, d, ang)], flush=True)
    n = idx[0]; sun6 = np.r_[orb.body(10, tj[n]), orb.K[0, 10].compute_and_differentiate(tj[n])[1] / orb.AU]; p = T.pos(np.array([tj[n]]))[0, 0]; i0 = int(np.argmin(abs(T.t - tj[n]))); me = orb.elements(T.S[i0, 0], T.t[i0])
    Y = np.array(S[n][far], float); a, e, i, node, r = els(Y); sc = np.sqrt(((i - me['i']) / 1.0)**2 + (w(node - me['node']) * np.sin(np.radians(me['i'])) / 1.0)**2 + (np.log(np.abs(a) / me['a']) / 0.1)**2 + ((e - me['e']) / 0.1)**2)
    print('  mine: a %.2f e %.3f i %.2f node %.2f' % (me['a'], me['e'], me['i'], me['node']))
    for j in np.argsort(sc)[:5]: print('   by elements (states as heliocentric) score %.1f' % sc[j], name[far[j]], 'a %.2f e %.3f i %.2f node %.2f r %.1f' % (a[j], e[j], i[j], node[j], r[j]), 'U', z['U'][far[j]], z['arc'][far[j]])
    g = lambda c: np.array([float(x.get(c)) if x.get(c) not in (None, '') else np.nan for x in SUP]); sc = np.sqrt(((g('i') - me['i']) / 1.0)**2 + np.nan_to_num((w(g('node') - me['node']) * np.sin(np.radians(me['i'])) / 1.0)**2) + np.nan_to_num((np.log(np.abs(g('a')) / me['a']) / 0.1)**2) + np.nan_to_num(((g('e') - me['e']) / 0.1)**2)); sc = np.where(np.isfinite(sc), sc, 1e9)
    for j in np.argsort(sc)[:5]: print('   supp score %.1f' % sc[j], {c: SUP[j].get(c) for c in ('name', 'mpc', 'a', 'e', 'i', 'node', 'peri', 'H', 'src')})
