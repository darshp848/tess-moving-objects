"""C56 (track and ground places) joined with the published places of the two objects of like orbit, NVST7803 and CKB1301. c56_like.py KNOWNDIR TRACKS.json WORKDIR"""
import sys; from tight import *
Q = dict(np.load(D / 'places.npz')); o = orbit_of('C56', 'C56')
for w in ('nvst7803', 'ckb1301'):
    k = [i for i in range(len(Q['t'])) if w in (str(Q['name'][i]) + str(Q['src'][i])).lower()]; k = [i for i in k if Q['st'][i] and Q['t'][i] < 2461440]; S = sorted({(round(float(Q['t'][i]), 5), float(Q['ra'][i]), float(Q['de'][i]), str(Q['st'][i])) for i in k}); print(w, len(S), S[:2], S[-1:])
    if not S: continue
    S = [S[j] for j in np.unique(np.linspace(0, len(S) - 1, 6).astype(int))]; t = np.array([s[0] for s in S]) + UT; X = np.c_[t, A.uv(np.array([s[1] for s in S]), np.array([s[2] for s in S])), np.array([A.site(t[j:j + 1], s[3])[0] for j, s in enumerate(S)]), np.full(len(S), 1.)]
    q = np.argsort(o['F'].cl.p[:, 4]); r = o['F'].run(np.concatenate([o['R'], X]), [o['p']] + [o['F'].cl.p[q[j]] for j in (100, 750, 1400)]); r.pop('best', None); print('   joint', r, flush=True)
