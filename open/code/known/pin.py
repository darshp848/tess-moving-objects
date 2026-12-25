"""One signal with TESS places (observer given) and ground places, orbit fitted, then every list. pin.py KNOWNDIR TRACKS.json OBSDIR SIGNAL a e i node peri"""
import sys; from tight import *
no = sys.argv[4]; a0, e0, i0, n0 = map(float, sys.argv[5:9]); w0 = float(sys.argv[9]); t00 = time.time(); OB = json.load(open(f'{W}/obs_{no}.json')); t = np.array([x[0] for x in OB]) + 2400000.5 + UT; sun = lambda t: A.S[0, 10].compute(t).T / A.AU
pos = np.array([np.array(x[4]) - sun(t[k]) if isinstance(x[4], list) else A.site(t[k:k + 1], x[4].upper())[0] for k, x in enumerate(OB)]); U = A.uv(np.array([x[1] for x in OB]), np.array([x[2] for x in OB])); er = np.array([max(x[3], .2) for x in OB]); g = er > 1
# the blind track of the signal's own sector, three of its nine points, 12 arcsec each
F9 = Fit(type('X', (), dict(o=TR[no], m=cloud.M(TR[no]['sector'], TR[no]['track']), sig=12.))()); k9 = [1, 4, 7] if len(sys.argv) > 10 else []; t = np.r_[F9.t[k9], t]; pos = np.r_[F9.O[k9], pos]; U = np.r_[F9.U[k9], U]; er = np.r_[np.full(len(k9), 12.), er]; g = np.r_[np.full(len(k9), True), g]; OB = [[F9.t[q] - 2400000.5 - UT, 0, 0, 12., [0, 0, 0]] for q in k9] + OB
od = np.argsort(t); t, pos, U, er, g = t[od], pos[od], U[od], er[od], g[od]; OB = [OB[q] for q in od]; GI = next(q for q in range(len(OB)) if isinstance(OB[q][4], str))      # GI: the ground place
chk = np.stack([np.interp(t[g], TESS[:, 0], TESS[:, j]) for j in (1, 2, 3)], 1) - np.array([sun(x) for x in t[g]]); print(no, 'observer check, km', np.round(np.linalg.norm(chk - pos[g], axis=1) * A.AU).max())
E, N = basis(U); tref = t[GI]; st = lambda a, e, M: elements_to_state(a * (1 - e), e, *np.radians([i0, n0, w0]), M / (np.sqrt(K2) / a**1.5))[0]
Ms = np.linspace(-np.pi, np.pi, 40001); M0 = min(Ms, key=lambda M: np.linalg.norm((lambda v: v / np.linalg.norm(v))(st(a0, e0, M)[:3] - pos[GI]) - U[GI])); y0 = st(a0, e0, M0); sc = np.r_[np.full(3, .01), np.full(3, 1e-6)]
if a0 == 0:      # no elements given: start from the member of the orbit cloud nearest to the places
    cl = cloud.Cloud(no, n=3000, span=5, seed=5, track=TR[no]); Hc = np.ascontiguousarray(cl.S['helio']); Jc = np.asarray(cl.S['jd']) * np.ones(len(Hc)); bd = min(range(len(Hc)), key=lambda q: (np.linalg.norm(model(Hc[q], Jc[q], t, pos, T, gm, G0, 4.) - U, axis=1)**2).sum()); y0 = Hc[bd].copy()
    drift(y0, tref - Jc[bd])
def res(z):
    y = y0 + z * sc; d = model(y, tref, t, pos, T, gm, G0, 4.) - U; r = np.linalg.norm(y[:3]); b = (y[3:] @ y[3:]) * r / (2 * K2); return np.r_[(d * E).sum(1) * AS / er, (d * N).sum(1) * AS / er, 40 * max(0, b - 1), (y[:3] @ y[3:]) / r / np.sqrt(2 * K2 / r) / .5]
def el(y): X, V = y[:3], y[3:]; er_ = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]]); X, V = er_ @ X, er_ @ V; L = np.cross(X, V); ev = np.cross(V, L) / K2 - X / np.linalg.norm(X); e = np.linalg.norm(ev); h = L / np.linalg.norm(L); nd = np.array([-h[1], h[0], 0]); nd /= np.linalg.norm(nd); w = np.degrees(np.arctan2(np.cross(nd, ev) @ h, nd @ ev)) % 360; return np.array([1 / (2 / np.linalg.norm(X) - V @ V / K2), e, np.degrees(np.arccos(h[2])), L @ L / K2 / (1 + e), np.degrees(np.arctan2(h[0], -h[1])) % 360, w, np.linalg.norm(X)])
z = np.zeros(6)
for _ in range(3): r = least_squares(res, z, x_scale='jac', max_nfev=200); z = r.x
y = y0 + z * sc; cv = np.linalg.pinv(r.jac.T @ r.jac); w, v = np.linalg.eigh(cv); dr = y + (np.random.default_rng(3).normal(size=(300, 6)) * np.sqrt(np.maximum(w, 0)) @ v.T) * sc; b = (dr[:, 3:]**2).sum(1) * np.linalg.norm(dr[:, :3], axis=1) / (2 * K2); dr = dr[b < 1][:60]; P5 = np.percentile([el(q) for q in dr], [16, 84], axis=0).round(3); f = r.fun; n = len(t)
print('chi2 %.1f for %d' % ((f[:2 * n]**2).sum(), 2 * n - 6), 'offsets arcsec', np.round(np.c_[f[:n] * er, f[n:2 * n] * er], 2).tolist()); print('a e i q node peri r', el(y).round(3).tolist(), '68%', P5.tolist(), 'draws', len(dr))
m = model(y, tref, np.array([t[GI], t[GI] + 1 / 24]), np.array([A.site(np.array([x]), OB[GI][4].upper())[0] for x in (t[GI], t[GI] + 1 / 24)]), T, gm, G0, 4.); print('motion of the orbit at the last ground place, arcsec/h', unit2(m[None, :1], m[None, 1:])[0, 0].round(2).tolist())
o = dict(tab=tables(np.r_[y[None], dr], tref)); EN = A.earth(DAYS); c, uu = where(o, DAYS, EN); x, _ = off(c, uu, c); sd = np.sqrt((x**2).sum(-1).mean(1)); ey = {yy: round(float(np.interp(dt.date(yy, 1, 6).toordinal() + 1721425., DAYS, sd)) / 60, 2) for yy in range(2012, 2027, 2)}; print('error, arcmin, on 6 January', ey, flush=True); out = dict(elements=el(y).tolist(), range68=P5.tolist(), helio_state=y.tolist(), epoch=float(tref), error_arcmin=ey)
# 1 catalogue at the sector dates and at the ground date, two-body from the nearest saved day
Sx = np.load(D / 'states.npy', mmap_mode='r'); ob = np.load(D / 'objects.npz'); tj, a_, H_, nm = ob['tj'], ob['a'], ob['H'], ob['name']; out['nearest'] = []
for q in sorted({0, GI}):
    k = int(np.argmin(abs(tj - t[q]))); v = observe(np.array(Sx[k], float), t[q] - tj[k], np.zeros(3), pos[q]); s = np.linalg.norm(v[:, :3] - model(y, tref, t[q:q + 1], pos[q:q + 1], T, gm, G0, 4.)[0], axis=1) * AS / 60; s[v[:, 3] <= 0] = 9e9; L = np.argsort(s)[:3]; far = np.flatnonzero((a_ > 5.5) | (a_ < 0)); far = far[np.argsort(s[far])[:4]]; F_ = lambda Z_: [(str(nm[z]), round(float(s[z]), 1), 'r %.1f H %.1f' % (v[z, 4], H_[z])) for z in Z_]; KN = {'u': v[:, :3].astype(np.float32)} if q == GI else {}; out['nearest'].append((OB[q][0], F_(L), F_(far))); print('MJD %.2f nearest arcmin' % OB[q][0], F_(L), 'distant', F_(far), '(days from saved states: %.0f)' % (t[q] - tj[k]), flush=True); del v
del Sx, a_, H_
# 2 own dates
TL, UL, RL, NL, IL, EL = lists(); i = np.clip(np.round(TL - DAYS[0] - .5).astype(int), 0, len(DAYS) - 2); cc = (c[i] + c[i + 1]) / 2; ME = el(y); mv = [(0, 0), (1.5, 1), (-2, .5), (1, -2)]; cnt = []; cnt2 = []
for a, e in mv:
    s = np.linalg.norm(shifted(UL, a, e) - cc, axis=1) * AS; h = np.flatnonzero((s < 4 * sd[i] + 60) & (EL[:, 0] > 4)); lk = [z for z in h if abs(EL[z, 2] - ME[2]) < 6 and abs((EL[z, 3] - ME[4] + 180) % 360 - 180) < 25 and abs(np.log(EL[z, 0] / ME[3])) < .3]; cnt.append(len(h)); cnt2.append(len(lk))
    if not a: out['own'] = [(str(NL[z]), str(IL[z]), round(float(s[z] / 60), 1), round(float(sd[i[z]] / 60), 1), EL[z, :5].round(2).tolist()) for z in lk]; H1 = [(str(NL[z]), str(IL[z]), round(float(s[z] / 60), 1), EL[z, :5].round(2).tolist()) for z in h[np.argsort(s[h])][:4]]
out['own_counts'] = [cnt, cnt2]; print('own day, q > 4, inside 4 sigma: signal and 3 moved', cnt, 'of like orbit', cnt2, out['own'][:5], 'nearest', H1, flush=True)
# 3 shape
hh = lambda i_, n_: np.stack([np.sin(i_) * np.sin(n_), -np.sin(i_) * np.cos(n_), np.cos(i_)], -1); h0 = hh(*np.radians([ME[2], ME[4]])); RP = [(r['name'], r['src'][-50:], r['q'], r['e'], r['i'], r['node'], r['peri']) for r in json.load(open(D / 'reported.json'))]; out['like'] = []
for tag, E_, nn, ii in (('reported', np.array([r[2:] for r in RP]), [r[0] for r in RP], [r[1] for r in RP]), ('MPC, comets', EL[:, :5], NL, IL)):
    gg = np.degrees(np.arccos(np.clip(hh(*np.radians(E_[:, 2:4].T)) @ h0, -1, 1))); k = np.flatnonzero((gg < 5) & (abs(np.log(E_[:, 0] / ME[3])) < .25)); k = k[np.argsort(gg[k])][:6]; L = [(str(nn[z]), str(ii[z]), 'plane %.1f deg' % gg[z], E_[z].round(2).tolist()) for z in k]; out['like'].append(L); print('like plane and q,', tag, L, flush=True)
u9 = model(y, tref, t[GI:GI + 1], pos[GI:GI + 1], T, gm, G0, 4.)[0]
for x_ in out['like'][1]:
    q = [z for z in np.flatnonzero(nm == x_[0])]
    if q: print('   ', x_[0], 'was %.1f deg away at the last ground place' % np.degrees(np.linalg.norm(KN['u'][q[0]] - u9)))
del ob, nm, KN
# 3b short arcs of like plane, joint fit with the places of their own dates
def joint6(X):
    tt = np.r_[t, X[:, 0]]; pp = np.r_[pos, X[:, 4:7]]; UU = np.r_[U, X[:, 1:4]]; ee = np.r_[er, X[:, 7]]; o_ = np.argsort(tt); tt, pp, UU, ee = tt[o_], pp[o_], UU[o_], ee[o_]; E1, N1 = basis(UU)
    def rs(z): yy = y + z * sc; d = model(yy, tref, tt, pp, T, gm, G0, 4.) - UU; b = (yy[3:] @ yy[3:]) * np.linalg.norm(yy[:3]) / (2 * K2); return np.r_[(d * E1).sum(1) * AS / ee, (d * N1).sum(1) * AS / ee, 40 * max(0, b - 1)]
    if not np.isfinite(rs(np.zeros(6))).all(): return 1e9, 0., []
    q = least_squares(rs, np.zeros(6), x_scale='jac', max_nfev=60); return float(2 * q.cost), float(chi2.sf(2 * q.cost, 2 * len(tt) - 6)), el(y + q.x * sc).round(2).tolist()
Lj = []; nt = 0
for fn in ('anchors.npz', 'anchors_multi.npz', 'anchors_orb.npz'):
    Z3 = {k_: v_ for k_, v_ in np.load(D / fn).items()}; Q3 = Z3['P']; nn3 = np.isfinite(Q3[:, :, 0]).sum(1); w3 = np.flatnonzero((Q3[:, 0, 0] > LO + 40) & (Q3[np.arange(len(Q3)), nn3 - 1, 0] < HI - 40)); u3 = seen(o['tab'], TG, Q3[w3, 0, 0], Q3[w3, 0, 4:7], G0)[..., :3]; s3 = np.degrees(np.linalg.norm(u3 - Q3[w3, 0, None, 1:4], axis=-1)).min(1); e3 = np.interp(Q3[w3, 0, 0], DAYS, sd) / 3600
    for q in np.flatnonzero(s3 < 4 * e3 + .1)[np.argsort(s3[s3 < 4 * e3 + .1])][:150]: nt += 1; J3 = joint6(Q3[w3[q], :nn3[w3[q]]]); Lj.append((round(J3[0], 1), float('%.2g' % J3[1]), str(Z3['name'][w3[q]]), str(Z3['info'][w3[q]])[:60], J3[2]))
Lj.sort(); out['joint'] = dict(tried=nt, best=Lj[:8]); print('joint fits with places of others (cloud within 4 sigma):', nt, Lj[:4], flush=True)
# 4 tracklets, whole file
Q = {k: v for k, v in np.load(D / 'itf_all.npz').items() if k != 'n'}; qt = Q['t']; j = np.clip((qt - DAYS[0]).astype(int), 0, len(DAYS) - 2); ok = np.flatnonzero((qt > DAYS[0]) & (qt < DAYS[-1]) & (sd[j] < 5400)); qt = qt[ok]; j = j[ok]; qu = A.uv(Q['ra'][ok], Q['dec'][ok]); qv = np.stack([Q['vx'][ok], Q['vy'][ok]], 1); qd = Q['dt'][ok]; qk = Q['key'][ok]; qm = Q['mag'][ok]; del Q; f_ = (qt - DAYS[j])[:, None]; cq = c[j] * (1 - f_) + c[j + 1] * f_; vq = unit2(c[j][:, None], c[j + 1][:, None])[:, 0]; rg = np.random.default_rng(8); mv = [(0., 0.)] + [(s * np.cos(a), s * np.sin(a)) for s, a in zip(rg.uniform(.7, 3, 10), rg.uniform(0, 2 * np.pi, 10))]; C_ = []; SPC = json.load(open(D / 'space_places.json')); sp = np.array([str(q) in SPC for q in qk]); BAD = np.array([str(q)[7:10] not in A.CO for q in qk]) & ~sp; print('spacecraft tracklets with places', sp.sum(), 'without', BAD.sum())
def stn(K, f=0):      # observer of tracklet K at its first (0) or last (1) place
    tt_ = qt[K:K + 1] + f * qd[K]; k_ = str(qk[K]); return A.earth(tt_)[0] + np.array(SPC[k_][f]) if k_ in SPC else A.site(tt_, k_[7:10])[0]
print('tracklets in the years where the error is under 1.5 deg:', len(qt), (mpcdate(qt.min()), mpcdate(qt.max())))
gr = [z for z in range(n) if isinstance(OB[z][4], str)]
def joint6(X):
    tt = np.r_[t, X[:, 0]]; pp = np.r_[pos, X[:, 4:7]]; UU = np.r_[U, X[:, 1:4]]; ee = np.r_[er, X[:, 7]]; o_ = np.argsort(tt); tt, pp, UU, ee = tt[o_], pp[o_], UU[o_], ee[o_]; E1, N1 = basis(UU)
    def rs(z): yy = y + z * sc; d = model(yy, tref, tt, pp, T, gm, G0, 4.) - UU; b = (yy[3:] @ yy[3:]) * np.linalg.norm(yy[:3]) / (2 * K2); return np.r_[(d * E1).sum(1) * AS / ee, (d * N1).sum(1) * AS / ee, 40 * max(0, b - 1)]
    if not np.isfinite(rs(np.zeros(6))).all(): return 1e9, 0., []
    q = least_squares(rs, np.zeros(6), x_scale='jac', max_nfev=60); return float(2 * q.cost), float(chi2.sf(2 * q.cost, 2 * len(tt) - 6)), el(y + q.x * sc).round(2).tolist()
for a, e in mv:
    w_ = shifted(qu, a, e); k = np.flatnonzero(np.linalg.norm(w_ - cq, axis=1) * AS < 5 * sd[j] + 60 + 1500 * (sp | BAD)); M_ = []; n1 = 0; good = 0
    if len(k):
        O_ = np.array([stn(q) for q in k]); c1, u1 = where(o, qt[k], O_); xx, dw = off(c1, u1, w_[k]); m2, sg = mahal(xx, dw, 1.5); dv = np.hypot(*(qv[k] - vq[k]).T); g2 = m2 < 20; n1 = int(g2.sum()); g2 &= (qd[k] < .003) | (dv < 3 * (.12 * np.hypot(*vq[k].T) + 1.5 / np.maximum(qd[k], .003)))
        for q in np.flatnonzero(g2):
            K = k[q]; u0 = w_[K]; e1, n2 = basis(u0[None]); u2 = u0 + (e1[0] * qv[K, 0] + n2[0] * qv[K, 1]) * qd[K] / AS; X = np.array([[qt[K], *u0, *O_[q], .7], [qt[K] + qd[K], *(u2 / np.linalg.norm(u2)), *stn(K, 1), .7]]); J = joint6(X); good += J[1] > .01; M_.append((round(J[0], 1), float('%.2g' % J[1]), str(qk[K]), 'mag %.1f' % qm[K], 'off %.1f of %.1f arcmin' % (np.hypot(*dw[q]) / 60, sg[q] / 60), 'motion %.0f %.0f expected %.0f %.0f "/d' % (*qv[K], *vq[K]), J[2]))
    M_.sort(); C_.append((n1, len(M_), good))
    if not a: out['tracklets'] = M_[:12]; print('tracklets: region, like motion, joint orbit', C_[0], M_[:6], flush=True)
out['tracklet_counts'] = C_; print('   moved copies', C_[1:], flush=True)
# 5 places of others
Q = dict(np.load(D / 'places.npz')); pt = Q['t'] + UT; k = np.flatnonzero((pt > DAYS[0]) & (pt < DAYS[-1])); k = k[sd[(pt[k] - DAYS[0]).astype(int)] < 5400]; pt = pt[k]; pu = A.uv(Q['ra'][k], Q['de'][k]); s_ = Q['st'][k]; po = np.zeros((len(pt), 3))
for q in np.unique(s_): z = s_ == q; po[z] = A.site(pt[z], q)
c1, u1 = where(o, pt, po); xx, dw = off(c1, u1, pu); m2, sg = mahal(xx, dw, 5.); s = np.hypot(*dw.T); z = np.flatnonzero(m2 < 16); P3 = {}
for q in z: P3.setdefault((str(Q['name'][k[q]]), str(Q['src'][k[q]])[-55:]), []).append(round(float(s[q] / 60), 1))
L = sorted((min(v_), k_, len(v_)) for k_, v_ in P3.items()); z = np.argsort(s)[:3]; out['places'] = dict(inside=L[:12], n=len(L), nearest=[(str(Q['name'][k[q]]), str(Q['src'][k[q]])[-55:], round(float(s[q] / 60), 1), 'error %.1f' % (sg[q] / 60)) for q in z]); print('places of others compared', len(pt), 'inside 4 sigma', len(L), L[:6], 'nearest', out['places']['nearest'])
F1 = D / 'pin.json'; J = json.load(open(F1)) if F1.exists() else {}; J[no] = out; json.dump(J, open(F1, 'w'), indent=0, default=str); print('%.0f s' % (time.time() - t00), 'done')
