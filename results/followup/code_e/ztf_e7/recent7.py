"""The fitted orbit carried to every month of 2025 and 2026 against all distant objects (a > 5.5 au or unbound) in worker D's
states: place, motion and distance at that date. Method of ../recent.py. Objects with short arcs of 2025 or 2026 have good places
near those dates only. python recent7.py RUN:STAGE ..."""
import sys, resource; from e7 import *; from astropy.time import Time
z = np.load('/root/work/kd/objects.npz'); a_ = z['a']; d = np.flatnonzero((a_ > 5.5) | (a_ < 0)); nm_ = z['name'][d]; arc = z['arc'][d]; tj = z['tj']; el_ = {k: z[k][d] for k in ('a', 'e', 'i') if k in z.files}; D = np.load('/root/work/kd/states.npy', mmap_mode='r'); print('distant objects', len(d), 'states until', Time(tj[-1], format='jd').iso[:10], 'peak memory MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
for q in sys.argv[1:]:
    n, k = q.split(':'); h, S = pickle.load(open(W + f'run/{n}/stage_{k}.pkl', 'rb')); C = f.Cloud(S, 300, -30, 2950 if n[0] in 'pq' else 2650, h=8.); best = {}
    for ts in [f'{y}-{m:02}-15' for y in (2025, 2026) for m in range(1, 13)]:
        t = Time(ts).tdb.jd; ob = (known.eph()[0, 3].compute(t) + known.eph()[3, 399].compute(t)) / known.AU; i = int(np.argmin(abs(tj - t))); Y = np.array(D[i][d], float); dt = t - tj[i]
        def view(dt, ob, t): p = Y[:, :3] + Y[:, 3:] * dt - orbit.GM * Y[:, :3] / np.linalg.norm(Y[:, :3], axis=1)[:, None]**3 * dt**2 / 2; w = p + known.sun_state(t)[0][0] - ob; w = w - Y[:, 3:] * (np.linalg.norm(w, axis=1) / orbit.C)[:, None]; return w / np.linalg.norm(w, axis=1)[:, None], np.linalg.norm(p, axis=1)
        ob2 = (known.eph()[0, 3].compute(t + 1) + known.eph()[3, 399].compute(t + 1)) / known.AU; u, r = view(dt, ob, t); u2, _ = view(dt + 1, ob2, t + 1); v, _, r0 = C.O.seen(t, ob); v2 = C.O.seen(t + 1, ob2)[0]; m, m2 = [x.mean(1) / np.linalg.norm(x.mean(1)) for x in (v, v2)]
        sep = np.degrees(np.linalg.norm(u - m, axis=1)); mot = np.linalg.norm((u2 - u) - (m2 - m), axis=1) * 206265
        for j in np.flatnonzero(sep < 1.0):
            if mot[j] < 15: best.setdefault(j, []).append((round(float(sep[j]), 3), ts, round(float(mot[j]), 1), round(float(r[j]), 1)))
        if ts[5:7] in ('01', '07'): print(n, ts, 'our place', [round(float(x), 3) for x in known.unit2sky(m)], 'spread arcsec %.1f' % (np.degrees(np.linalg.norm(v - m[:, None], axis=0)).std() * 3600), 'r %.1f' % r0.mean(), 'objects within 1 deg', int((sep < 1).sum()), 'nearest deg %.3f' % sep.min())
    print(n, 'within 1 deg and motion within 15 arcsec/day in some month:', len(best))
    for j, L in sorted(best.items(), key=lambda x: min(x[1]))[:12]: print('   ', nm_[j], 'arc', arc[j], {k_: round(float(v[j]), 3) for k_, v in el_.items()}, '(deg, date, motion difference arcsec/day, r) nearest', min(L), 'months', len(L))
