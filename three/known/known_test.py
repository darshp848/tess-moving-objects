"""Known answers, part 2: known distant objects treated like ours. known_test.py UNN.npz CMT.npz OUT.json
Chosen by a fixed seed: unnumbered objects of the MPC file, a over 15 au, eight or more oppositions (6 of them), 2 with i over 90 deg, and comet C/2014 UN271. "Ours": up to 12 positions, at most 2 a night, from two seasons in a row."""
import sys, gzip, json, numpy as np, core
from mine import ours; solve = ours.solve; from core import Set, unit
C = []; R = []
for l in gzip.open(core.DL / 'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1'):
    if len(l) < 200 or l[:5].strip().isdigit() and len(l[:7].strip()) <= 5: continue
    try: a, i, o = float(l[92:103]), float(l[59:68]), int(l[123:126])
    except ValueError: continue
    if a > 15 and len(l[:7].strip()) == 7: (C if o >= 8 and i < 90 else R if o >= 4 and i > 90 else []).append((l[:7], l[166:194].strip()))
rng = np.random.default_rng(20261225); pick = [C[k] for k in rng.permutation(len(C))[:6]] + [R[k] for k in rng.permutation(len(R))[:2]]; print(len(C), len(R), 'to choose from', pick)
Z = np.load(sys.argv[1]); K = np.ascontiguousarray(Z['key']).view('S12').ravel(); J, A, D, G = Z['jd'], Z['ra'], Z['dec'], Z['stn']; zc = np.load(sys.argv[2]); KC = np.ascontiguousarray(zc['key']).view('S12').ravel(); out = {}
for p, nm in pick + [('K14UR1N', 'C/2014 UN271')]:
    if nm[0] == 'C': k = np.flatnonzero(np.char.find(KC, b'K14UR1N') >= 0); j, a, d, g = (zc[x][k] for x in ('jd', 'ra', 'dec', 'stn'))
    else: k = np.flatnonzero(K == b'     ' + p.encode()); j, a, d, g = J[k], A[k], D[k], G[k]
    o = np.argsort(j); j, a, d, g = j[o], a[o], d[o], g[o]; obs = [core.ground(x, y.tobytes().decode()) for x, y in zip(j, g)]; ok = np.array([x is not None for x in obs]); best = None
    for t in np.arange(j.min(), j.max(), 60):
        m = np.flatnonzero(ok & (j >= t) & (j < t + 700)); q = []
        for x in m:
            if sum(abs(j[y] - j[x]) < .5 for y in q) < 2: q.append(x)
        nn = len({int(j[x]) for x in q}); 
        if len(q) >= 6 and np.ptp(j[q]) > 300 and (best is None or nn > best[0]): best = nn, q
    if best is None: print(nm, 'no two seasons'); continue
    q = np.array(best[1]); q = q[np.unique(np.linspace(0, len(q) - 1, 12).round().astype(int))]; s = Set(core.utc2tdb(j[q]), np.array([obs[x][0] for x in q]), unit(a[q], d[q]), np.full(len(q), .3)); fr, pp, c, conv, V = solve(s); X = core.tostate(pp, fr.F, fr.o0)
    out[nm] = dict(packed=p, state=X.tolist(), epoch=fr.t0, p=pp.tolist(), F=fr.F.tolist(), o0=fr.o0.tolist(), cov=V.tolist(), used=len(q), jd=[float(j[q].min()), float(j[q].max())], all_positions=len(j), all_from_to=[float(j.min()), float(j.max())]); el = core.elements(X, fr.t0); print(nm, 'used', len(q), 'of', len(j), 'years %.1f to %.1f' % tuple(2000 + (np.array(out[nm]['jd']) - 2451545) / 365.25), 'chi2 %.1f' % c, conv, 'a %.1f e %.2f i %.1f r %.1f' % tuple(el[x] for x in ('a', 'e', 'i', 'r')), flush=True)
json.dump(out, open(sys.argv[3], 'w'))
