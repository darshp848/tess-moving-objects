"""Signals with ground places: one orbit through track and places, then compared with every list. ground.py KNOWNDIR TRACKS.json PREDDIR C76 C17 ...
1 all 1.6 million catalogue orbits at the ground dates (within 5 arcmin); 2 isolated tracklets 2018 to 2026 near the predicted place; 3 joint fit of track, ground places and the places of anchors*.npz; same with the orbit's places shifted by 0.5 deg."""
import sys; from cloudfit import *; import cloud
TR = {o['no']: o for o in json.load(open(sys.argv[2]))}; PD = sys.argv[3]; ob_ = np.load(D / 'objects.npz'); ST = np.load(D / 'states.npy', mmap_mode='r'); tj = ob_['tj']; NM = ob_['name']; H = ob_['H']; res = {}
def fitg(o, R_, extra=None, st=None):
    cl = cloud.Cloud(o['no'], n=1500, span=5, track=o); F = Fit(cl); Q = R_ if extra is None else np.concatenate([R_, extra])
    if st is None: st = [cl.p[np.argsort(cl.p[:, 4])[int(q)]] for q in (75, 400, 750, 1100, 1425)]
    return cl, F, F.run(Q, st)
def state(cl, p): X, V = cl.m.state(p[None]); return np.r_[X[0], V[0]], 2457000 + cl.m.t0 - np.linalg.norm(X[0] - cl.m.R0) / C
for no in sys.argv[4:]:
    o = TR[no]; G = json.load(open(f'{PD}/{no}_obs.json')); t = np.array([g[0] for g in G]) + 2400000.5 + 69.18 / 86400; R_ = np.c_[t, A.uv(np.array([g[1] for g in G]), np.array([g[2] for g in G])), A.site(t, 'W84'), np.maximum([g[3] for g in G], .2)]
    cl, F, f = fitg(o, R_); p = f.pop('best'); print('==', no, 'orbit', f, flush=True); d = res[no] = dict(orbit=f)
    # numerical covariance from the residuals of track and places
    y, j = state(cl, p); d.update(state_helio=y.tolist(), epoch=float(j)); sc = np.array([3e-6, 3e-6, 1.5e-7, 1.5e-7, .003, 2e-6]); tt = np.r_[F.t, t]; OO = np.r_[F.O, R_[:, 4:7]]; ee = np.r_[F.sig * 1.5, R_[:, 7]]; od = np.argsort(tt); tt, OO, ee = tt[od], OO[od], ee[od]
    pred = lambda q, t_, O_: (lambda s: model(s[0], float(s[1]), t_, O_, T, gm, G0, 4.))(state(cl, q))
    m0 = pred(p, tt, OO); Jm = np.array([((pred(p + np.eye(6)[k] * sc, tt, OO) - m0) * AS / ee[:, None]).ravel() for k in range(6)]).T; pr = np.array([0, 0, 0, 0, 1 / .7, 1 / (.7 * np.sqrt(2 * K2 / f['r']) / np.exp(p[4]))]) * sc; cv = np.linalg.inv(Jm.T @ Jm + np.diag(pr**2)); rng = np.random.default_rng(1); dr = p + rng.multivariate_normal(np.zeros(6), cv, 150, check_valid='ignore') * sc
    good = [k for k in range(150) if (lambda X, V: (V @ V) * np.linalg.norm(X) < 2 * K2)(*[z[0] for z in cl.m.state(dr[k][None])])]; dr = dr[good][:80]; SS = np.array([state(cl, q)[0] for q in dr]); JJ = np.array([float(state(cl, q)[1]) for q in dr]); of = np.round(JJ - G0) - (JJ - G0); Y = np.ascontiguousarray(SS)
    for k in range(len(Y)): drift(Y[k], of[k])
    tab = propagate(Y, JJ + of, G0, .5, T, gm, TG, np.full(len(Y), 4, np.int64)).astype(float)
    # 1 catalogue
    for q in (0, len(G) - 1):
        k = int(np.argmin(abs(tj - t[q]))); e = R_[q, 4:7]; v = observe(np.array(ST[k], float), t[q] - tj[k], np.zeros(3), e); s = np.linalg.norm(v[:, :3] - R_[q, 1:4], axis=1) * AS; i = np.argsort(np.where(v[:, 3] > 0, s, 9e9))[:4]; a = np.flatnonzero((ob_['a'] > 5.5) & (v[:, 3] > 0)); a = a[np.argsort(s[a])[:3]]
        L = [(str(NM[z]), round(float(s[z] / 60), 2), 'H %.1f r %.1f' % (H[z], v[z, 4])) for z in i]; L2 = [(str(NM[z]), round(float(s[z] / 60), 1), 'H %.1f r %.1f U %s' % (H[z], v[z, 4], ob_['U'][z])) for z in a]; print(' MJD %.2f nearest orbits (arcmin)' % G[q][0], L, 'distant', L2, flush=True); d['nearest_%d' % q] = [L, L2]
    # 2 tracklets
    for sh in (0., .5, -.5):
        hit = []; n_ = 0
        for a in range(0, len(TG)):
            tc = G0 + TG[a]
            if not 2458230 < tc < 2461420: continue
            i = np.flatnonzero((it >= tc - 16) & (it < tc + 16) & (cd > .004)); 
            if not len(i): continue
            g = np.array([tc - 16, tc, tc + 16.]); u = seen(tab, TG, g, A.earth(g), G0)[..., :3]; mid = u[1].mean(0); mid /= np.linalg.norm(mid); rad = np.linalg.norm(u - mid, axis=-1).max() + .01 + np.radians(abs(sh)); w = iu[i]
            if sh: dd = np.degrees(np.arcsin(w[:, 2])) + sh; ra = np.degrees(np.arctan2(w[:, 1], w[:, 0])); w = A.uv(ra, dd)
            z = np.linalg.norm(w - mid, axis=1) < rad; i, w = i[z], w[z]
            if not len(i): continue
            u = seen(tab, TG, it[i], np.array([A.site(it[k:k + 1], str(I['key'][k])[7:10])[0] for k in i]), G0)[..., :3]; c = u.mean(1); c /= np.linalg.norm(c, axis=1)[:, None]; E, N = basis(c); du = u - c[:, None]; x = np.stack([(du * E[:, None]).sum(-1), (du * N[:, None]).sum(-1)], -1) * AS; dw = np.stack([((w - c) * E).sum(1), ((w - c) * N).sum(1)], -1) * AS
            u2 = seen(tab, TG, it[i] + cd[i], np.array([A.site(it[k:k + 1] + cd[k], str(I['key'][k])[7:10])[0] for k in i]), G0)[..., :3]
            for k in range(len(i)):
                S2 = np.cov(x[k].T) + np.eye(2); q2 = float(dw[k] @ np.linalg.solve(S2, dw[k]))
                if q2 < 16:
                    n_ += 1; vv = (unit2(u[k], u2[k]) / cd[i[k]]).mean(0); dv = np.hypot(*(iv[i[k]] - vv)); lim = .15 * np.hypot(*vv) + 1.2 / cd[i[k]]
                    if dv < 3 * lim: hit.append((round(q2, 1), str(I['key'][i[k]]), 'mag %.1f' % I['mag'][i[k]], 'off %.0f %.0f' % tuple(dw[k]), 'sigma %.0f' % np.sqrt(np.trace(S2)), i[k]))
        hit.sort(); out = []
        for h in hit[:25]:
            k = h[5]; u0 = iu[k]
            if sh: u0 = A.uv(np.degrees(np.arctan2(u0[1], u0[0])), np.degrees(np.arcsin(u0[2])) + sh)
            E, N = basis(u0[None]); u1 = u0 + (E[0] * iv[k, 0] + N[0] * iv[k, 1]) * cd[k] / AS; u1 /= np.linalg.norm(u1); ts = np.array([it[k], it[k] + cd[k]]); X = np.c_[ts, [u0, u1], A.site(ts, str(I['key'][k])[7:10]), [1., 1.]]; r = fitg(o, R_, X, [p])[2]; r.pop('best', None); out.append((*h[:5], r['chi2'], r['p']))
        out.sort(key=lambda h: h[5]); print(' tracklets, list moved by', sh, 'deg: in the region', n_, 'with fitting motion', len(hit), 'best', out[:4], flush=True); d['itf_%.1f' % sh] = dict(region=n_, motion=len(hit), best=[[str(z) for z in h] for h in out[:6]])
    # 3 observed places of others
    L = []
    for fn in ('anchors.npz', 'anchors_orb.npz', 'anchors_multi.npz'):
        z = np.load(D / fn); Q = z['P']; nn = np.isfinite(Q[:, :, 0]).sum(1); w = np.flatnonzero((Q[:, 0, 0] > LO + 40) & (Q[np.arange(len(Q)), nn - 1, 0] < HI - 40)); u = seen(tab, TG, Q[w, 0, 0], Q[w, 0, 4:7], G0)[..., :3]; s = np.degrees(np.linalg.norm(u - Q[w, 0, None, 1:4], axis=-1)).min(1)
        for k in np.argsort(s)[:12]:
            if s[k] > 3: break
            r = fitg(o, R_, Q[w[k], :nn[w[k]]], [p, dr[0], dr[1]])[2]; r.pop('best', None); L.append((r['chi2'], r['p'], str(z['src'][w[k]]), str(z['name'][w[k]]), str(z['info'][w[k]])[:50], round(float(s[k]), 3)))
    L.sort(); print(' joint with places of others: tried', len(L), 'best', L[:5], flush=True); d['joint'] = L[:12]
json.dump(res, open(D / 'ground.json', 'w'), indent=0, default=str)
