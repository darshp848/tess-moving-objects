"""Known-object checks on the fitted orbit: (1) every MPC and reported orbit with aphelion > 15 au at the date it was last observed
(MPC) or at 3 dates; (2) MPC isolated tracklets on the path."""
import sys, gzip; from e7 import *
nm, st, span = sys.argv[1], sys.argv[2], int(sys.argv[3]); h, S = pickle.load(open(W + f'run/{nm}/stage_{st}.pkl', 'rb')); C = f.Cloud(S, 60, -7000, 2900, h=8.); D = '0123456789ABCDEFGHIJKLMNOPQRSTUV'; J = lambda s: (np.datetime64(s) - np.datetime64('2000-01-01')).astype(int) + 2451544.5; R_ = []
with gzip.open(W + 'cache/MPCORB.DAT.gz', 'rt', encoding='latin1') as fh:
    for l in fh:
        if len(l) < 200: continue
        try: M, w, O, i, e, a = [float(l[p:q]) for p, q in ((26, 35), (37, 46), (48, 57), (59, 68), (70, 79), (92, 103))]; lo = l[194:202]; last = J(f'{lo[:4]}-{lo[4:6]}-{lo[6:8]}')
        except (ValueError, IndexError): continue
        if a * (1 + e) < 15 or not 2452000 < last < 2461400: continue
        R_.append((l[166:194].strip(), l[105], l[8:13].strip(), a, e, i, O, w, M, J(f"{ {'I':18,'J':19,'K':20}[l[20]]}{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}"), last))
hit = []; ca = {}
for r in R_:
    a, e, i, O, w, M, ep, t = r[3:]
    if t not in ca: U = C.at(t - 2400000.5); m = U.mean(1); ca[t] = m / np.linalg.norm(m)
    p, v = known.kepler_state(np.array([a * (1 - e)]), np.array([e]), np.array([np.radians(M) + np.sqrt(known.GMS / a**3) * (t - ep)]), *[np.array([np.radians(x)]) for x in (i, O, w)]); d = p[:, 0] + known.sun_state(t)[0][0] - known.eph()[0, 3].compute(t) / known.AU; sp = np.degrees(np.arccos(np.clip(d @ ca[t] / np.linalg.norm(d), -1, 1)))
    if sp < 2: hit.append((round(float(sp), 2), r[0], 'U ' + r[1], 'H ' + r[2], a, e, i, O, w, 'r %.1f' % np.linalg.norm(p), str(np.datetime64('2000-01-01') + int(t - 2451544.5))))
print(len(R_), 'MPC orbits with aphelion > 15 au; within 2 deg of our orbit when last observed:', len(hit)); [print('  ', x) for x in sorted(hit)[:8]]
q = f.tracklets(S, '/root/work/kd/mpc/itf.txt.gz', days=span, tol=30); print('isolated tracklets within', span, 'days: observations', q['observations'], 'within 30 arcsec', q['near'])
