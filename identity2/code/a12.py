"""A12: TESS + tracklet P10IKok (Aug 2018), then every isolated tracklet of 2010 to 2026 on that orbit's region; joint fit of all three. The same with the TESS + P10IKok orbit turned 0.5 to 3 deg along the ecliptic, 40 copies."""
import json, sys, numpy as np, core
from core import Set, Frame, fit, off, unit
W = core.DL.parent / 'work'; I = dict(np.load(W / 'itf.npz')); OB = dict(np.load(W / 'itf_obs.npz')); TR = json.load(open('../data/tracks.json')); k = TR['groups']['A12'][0]; q = TR['tracks'][k]; t = np.array(q['t']); T = Set(t, core.tess(t), unit(np.array(q['ra']), np.array(q['dec'])), np.full(9, 6.))
def trk(m, R=None): s = slice(I['s'][m], I['s'][m] + I['n'][m]); u = unit(OB['ra'][s], OB['dec'][s]); return Set(core.utc2tdb(OB['jd'][s]), core.ground(OB['jd'][s], I['key'][m].decode()[7:]), u if R is None else u @ R.T, np.full(int(I['n'][m]), .3))
m0 = [m for m in np.where(I['key'] == b'P10IKokF51')[0] if abs(I['t'][m] - 2458337.97) < 1][0]; G0 = trk(m0); S = G0 + T; fr = Frame(T); C = np.load('../data/clouds.npz'); X = C['A12']; t0 = float(C['A12_t0']); p, c, ok = fit(S, [fr.par(x, t0) for x in X[::150]], fr, 100); print('TESS + P10IKok: chi2 %.1f' % c, ok, {a: round(float(b), 3) for a, b in core.elements(core.tostate(p, fr.F, fr.o0), fr.t0).items()})
s = core.ST * 10; r0 = core.resid(p, fr.F, fr.o0, fr.t0, *S.args()); A = np.stack([(core.resid(p + e * s, fr.F, fr.o0, fr.t0, *S.args()) - r0) / 10 for e in np.eye(6)], 1); w, v = np.linalg.eigh(np.linalg.pinv(A.T @ A, rcond=1e-13)); P = p + np.random.default_rng(1).normal(size=(4000, 6)) * np.sqrt(np.maximum(w, 0)) @ v.T * core.ST; Y = np.array([core.tostate(x, fr.F, fr.o0) for x in P]); E = [core.elements(y, fr.t0) for y in Y]; Y = Y[[0 < e['e'] < 1 for e in E]][:2500]
g_ = np.where((I['n'] >= 2) & (I['dt'] > .1) & (I['dt'] < 12) & (I['t'] > fr.t0 - 900) & (I['t'] < fr.t0 + 900) & (I['key'] != b'P10IKokF51'))[0]; days = np.arange(fr.t0 - 905, fr.t0 + 906, 1.); ob = core.earth(days); Q = []
for y in Y: D = core.look(y, fr.t0, days, ob, core.P, core.MASS); Q.append((D / np.linalg.norm(D, axis=1)[:, None]).astype(np.float32))
Q = np.array(Q); U = unit(I['ra'][g_], I['dec'][g_]); tt = core.utc2tdb(I['t'][g_]); i = (tt - days[0]).astype(int); f = tt - days[0] - i; cen = Q.mean(0); cen /= np.linalg.norm(cen, axis=1)[:, None]; rad = np.arccos(np.clip((Q * cen).sum(2).min(0), -1, 1))
for y in (-300, -100, 100, 300, 700): print('  region %+d d: radius %.2f deg' % (y, np.degrees(rad[905 + y])))
def rot(a): ax = np.array([0, -np.sin(np.radians(23.4393)), np.cos(np.radians(23.4393))]); c, s = np.cos(a), np.sin(a); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) * c + s * K + (1 - c) * np.outer(ax, ax)
def scan(R):
    V = U @ R.T; j = np.where((V * cen[i]).sum(1) > np.cos(np.minimum(rad[i] + 2e-3, 1.5)))[0]; n = 0; L = []
    for m in j:
        q = Q[:, i[m]] * (1 - f[m]) + Q[:, i[m] + 1] * f[m]; d = np.linalg.norm(q / np.linalg.norm(q, axis=1)[:, None] - V[m], axis=1) * core.AS; b = d.argsort()[:3]
        if d[b[0]] > 900: continue
        vv = (Q[b[0], i[m] + 1] - Q[b[0], i[m]]) * core.AS / 24; e = np.array([-V[m, 1], V[m, 0], 0]); e /= np.linalg.norm(e); vx, vy = vv @ e, vv @ np.cross(V[m], e); h = g_[m]
        if np.hypot(vx - I['vx'][h], vy - I['vy'][h]) > max(3, .2 * np.hypot(vx, vy)) or core.ground(OB['jd'][I['s'][h]], I['key'][h].decode()[7:]) is None: continue
        n += 1; G1 = trk(h, R); S2 = G0 + G1 + T; z = fit(S2, [fr.par(Y[a], fr.t0) for a in b], fr, 80); o = off(z[0], S2, fr); a0, a1 = len(G0.t), len(G1.t); r = [float(np.sqrt((o[:a0]**2).mean())), float(np.sqrt((o[a0:a0 + a1]**2).mean())), float(np.hypot(*o[a0 + a1:].T).max())]
        if r[0] < .35 and r[1] < .35 and r[2] < 21: L.append((I['key'][h].decode(), str(np.datetime64('1970-01-01') + int(I['t'][h] - 2440587.5)), round(float(I['mag'][h]), 1), [round(x, 2) for x in r], {a: round(float(b_), 3) for a, b_ in core.elements(core.tostate(z[0], fr.F, fr.o0), fr.t0).items()}))
    return n, L
n, L = scan(np.eye(3)); print('real: tracklets near', n, 'one orbit with TESS and P10IKok:', len(L)); [print('  ', x) for x in L]; g = np.random.default_rng(4); c = [scan(rot(np.radians(g.choice([-1, 1]) * g.uniform(.5, 3)))) for _ in range(40)]; print('40 turned copies: near', sum(x[0] for x in c), 'pass', [len(x[1]) for x in c])
