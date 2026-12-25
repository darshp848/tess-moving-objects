"""Planted answer: false tracklets on the predicted path of A11 (true orbit = the new one, moved by a random draw of its errors) hidden under other names among the real isolated tracklets; the position screen must find them.  plant.py ITF.npz ORBIT.json OUT.npz"""
import sys, json, numpy as np, core
z = np.load(sys.argv[1]); L = {k: z[k] for k in z.files}; o = json.load(open(sys.argv[2]))['A11']; rng = np.random.default_rng(11); p = np.array(o['p']); V = np.array(o['cov']); d = np.sqrt(np.diag(V)); w, v = np.linalg.eigh(V / np.outer(d, d)); A = (v * np.sqrt(np.maximum(w, 0))) * d[:, None]
q = rng.permutation(len(L['s']))[:60]; n = 0
for m, i in enumerate(q):
    a, b = L['s'][i], L['n'][i]; stn = L['stn'][a].tobytes().decode(); g = core.ground(L['jd'][a:a + b], stn)
    if g is None or np.isfinite(L['sat'][a]).all() or L['jd'][a] < 2433400: continue
    D = core.look(core.tostate(p + A @ rng.normal(size=6), np.array(o['F']), np.array(o['o0'])), o['epoch'], core.utc2tdb(L['jd'][a:a + b]), g, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]
    L['ra'][a:a + b] = np.degrees(np.arctan2(D[:, 1], D[:, 0])) % 360 + rng.normal(0, .5, b) / 3600 / np.sqrt(1 - D[:, 2]**2); L['dec'][a:a + b] = np.degrees(np.arcsin(D[:, 2])) + rng.normal(0, .5, b) / 3600; L['key'][a:a + b] = np.frombuffer(('PLANT%03d' % m).ljust(12).encode(), 'u1'); n += 1
np.savez(sys.argv[3], **L); print('planted', n)
