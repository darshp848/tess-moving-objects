"""Orbit cloud of a match (published positions 0.15", TESS places 12" each) in the format of ztf.py. cloud_id.py GROUP DESIGNATION OUTNAME"""
import sys; g, des, nm = sys.argv[1:4]; sys.argv = ['x']
import json, numpy as np, core, ztf
from joint import mpcobs, tess, C, TR
d, _ = mpcobs(des); T = tess(g); T.sig = np.full(len(T.t), 12.); G = core.Set(d['t'], d['obs'], core.unit(d['ra'], d['dec']), np.full(len(d['t']), .15)); S = G + T; fr = core.Frame(T); J = [r for r in json.load(open('../results/joint_L.json')) if r['name'] == 'M:' + des][0]; p, c, ok = core.fit(S, [fr.par(np.array(J['state']), J['epoch'])], fr, 100)
s = core.ST * 10; r0 = core.resid(p, fr.F, fr.o0, fr.t0, *S.args()); A = np.stack([(core.resid(p + e * s, fr.F, fr.o0, fr.t0, *S.args()) - r0) / 10 for e in np.eye(6)], 1); D = np.sqrt(np.diag(A.T @ A)); cov = np.linalg.pinv((A.T @ A) / np.outer(D, D), rcond=1e-14) / np.outer(D, D) * np.outer(core.ST, core.ST); w, v = np.linalg.eigh(cov / np.outer(core.ST, core.ST)); z = np.random.default_rng(3).normal(size=(30000, 6)) * np.sqrt(np.maximum(w, 0)) @ v.T * core.ST
P = np.vstack([p, p + z]); mids = [np.mean(TR['tracks'][k]['t']) for k in TR['groups'][g]]; np.savez(ztf.W / f'{nm}_cloud.npz', P=P, F=fr.F, o0=fr.o0, t0=fr.t0, mid=mids, V=[0, 0]); print(des, 'chi2 %.1f' % c, ok, {k: round(float(x), 3) for k, x in core.elements(core.tostate(p, fr.F, fr.o0), fr.t0).items()})
X = ztf.states(P[:500], fr.F, fr.o0)
for m in mids:
    t = m + np.array([-45, 0, 45.]); ob = core.earth(t); Q = np.array([core.look(x, fr.t0, t, ob, core.P, core.MASS) for x in X]); Q /= np.linalg.norm(Q, axis=2)[..., None]
    for k in range(3): f = core.frame(Q[0, k]); q = np.stack([Q[:, k] @ f[0], Q[:, k] @ f[1]], 1) * core.AS; print('  JD %.1f' % t[k], 'RA %.4f Dec %+.4f' % (np.degrees(np.arctan2(Q[0, k, 1], Q[0, k, 0])) % 360, np.degrees(np.arcsin(Q[0, k, 2]))), '1 sigma %.1f x %.1f"' % tuple(np.sqrt(np.linalg.eigvalsh(np.cov(q.T)))[::-1]))
