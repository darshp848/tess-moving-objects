"""C17, C73, C76, C28, C56, C79 and this project's A9 against the repaired lists. tight2.py KNOWNDIR TRACKS.json WORKDIR A9STATE.json
1 all MPCORB orbits and JPL comets on their own last (first) day; 2 the whole tracklet file with 6 moved copies; 3 every published place of reported.py (TESS places as seen from TESS); 4 orbits of like shape, any e, in reported.json, JPL and MPC comets."""
import sys; A9F = sys.argv.pop(4); from tight import *
import gc
RP = [(o['name'], o['src'][-60:], o['q'], o['e'], o['i'], o['node'], o['peri']) for o in json.load(open(D / 'reported.json'))]; J = json.load(open(D / 'jpl/comets.json')); RP += [(r['full_name'].strip(), 'JPL comet', *[float(r[k]) for k in ('q', 'e', 'i', 'om', 'w')]) for r in (dict(zip(J['fields'], x)) for x in J['data'])]
for l in open(D / 'mpc/AllCometEls.txt', errors='replace'):
    try: RP.append((l[102:158].strip(), 'MPC comet', float(l[30:39]), float(l[41:49]), float(l[71:79]), float(l[61:69]), float(l[51:59])))
    except ValueError: pass
EP_ = np.array([r[2:] for r in RP]); TL, UL, RL, NL, IL, EL = lists(); Q = np.load(D / 'itf_all.npz'); qk, qt, qd, qm = Q['key'], Q['t'], Q['dt'], Q['mag']; qu = A.uv(Q['ra'], Q['dec']); qv = np.stack([Q['vx'], Q['vy']], 1); Z2 = np.load(D / 'places.npz'); pt = Z2['t'] + UT; k = (pt > DAYS[0]) & (pt < DAYS[-1]); pt = pt[k]; pu = A.uv(Z2['ra'][k], Z2['de'][k]); ps = Z2['st'][k]; pn = Z2['name'][k]; pf = Z2['src'][k]; po = np.zeros((len(pt), 3))
for c in np.unique(ps): z = ps == c; po[z] = A.site(pt[z], c)
z = (ps == 'C57') & (pt > TESS[0, 0]) & (pt < TESS[-1, 0]); po[z] = np.stack([np.interp(pt[z], TESS[:, 0], TESS[:, j]) for j in (1, 2, 3)], 1) - A.S[0, 10].compute(pt[z]).T / A.AU
def shape(y):
    X, V = y[:3], y[3:]; er = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]]); X, V = er @ X, er @ V; L = np.cross(X, V); ev = np.cross(V, L) / K2 - X / np.linalg.norm(X); e0 = np.linalg.norm(ev); return L / np.linalg.norm(L), ev / e0, L @ L / K2 / (1 + e0), e0
def dcr(y, T_): h0, P0, q0, e0 = shape(y); q, e = T_[:, 0], T_[:, 1]; i, O, w = np.radians(T_[:, 2:5].T); h = np.stack([np.sin(i) * np.sin(O), -np.sin(i) * np.cos(O), np.cos(i)], -1); P_ = np.stack([np.cos(O) * np.cos(w) - np.sin(O) * np.sin(w) * np.cos(i), np.sin(O) * np.cos(w) + np.cos(O) * np.sin(w) * np.cos(i), np.sin(w) * np.sin(i)], -1); ec = .5 * (e + e0); return np.sqrt((e - e0)**2 + np.log(np.maximum(q, 1e-3) / q0)**2 + (2 - 2 * h @ h0) + ec**2 * (2 - 2 * np.clip(P_ @ P0, -1, 1)))
def a9():
    d = json.load(open(A9F))['TESS and 23 May 2018']; y = np.array(d['state']); ep = 2458610.24; best = []
    for b in (0, 1): yy = y - b * np.r_[A.S[0, 10].compute(ep), A.S[0, 10].compute(ep + .5) - A.S[0, 10].compute(ep - .5)] / A.AU; h, P0, q0, e0 = shape(yy); best.append((abs(q0 - d['q'][0]) + abs(e0 - d['e'][0]), b, q0, e0, yy))
    best.sort(key=lambda x: x[0]); print('A9 state read as', ('heliocentric', 'barycentric')[best[0][1]], 'q %.3f e %.4f' % best[0][2:4]); yy = best[0][4]; cv = np.array(d['cov']); w, v = np.linalg.eigh((cv + cv.T) / 2); dr = yy + (np.random.default_rng(1).normal(size=(60, 6)) * np.sqrt(np.maximum(w, 0))) @ v.T; return dict(nm='A9', y=yy, ep=ep, tab=tables(np.r_[yy[None], dr], ep), fit=dict(q=best[0][2], e=best[0][3]), dates=[])
EN = A.earth(DAYS); rg = np.random.default_rng(21); mv = [(0., 0.)] + [(s * np.cos(a), s * np.sin(a)) for s, a in zip(rg.uniform(.7, 3, 6), rg.uniform(0, 2 * np.pi, 6))]; res = json.load(open(D / 'tight2.json')) if (D / 'tight2.json').exists() else {}; done = set(res)      # goes on where it stopped
for no, nm in [x for x in (('C28', 'A36'), ('A9', None), ('C17', 'A33'), ('C73', 'A34'), ('C76', 'A35'), ('C56', 'C56'), ('C79', 'C79')) if x[0] not in done]:
    try: o = orbit_of(no, nm) if nm else a9()
    except Exception as x_: print(no, 'orbit failed', repr(x_)[:200]); continue
    h0, P0, q0, e0 = shape(o['y']); c, u = where(o, DAYS, EN); x, _ = off(c, u, c); sd = np.sqrt((x**2).sum(-1).mean(1)); d = res[no] = dict(fit=o['fit'], q=q0, e=e0, error_arcsec={y: round(float(np.interp(dt.date(y, 7, 1).toordinal() + 1721425., DAYS, sd)), 1) for y in range(2016, 2027, 2)}); print('\n==', no, nm or '', 'places', len(o.get('R', [])), 'q %.2f e %.3f' % (q0, e0), o['fit'], d['error_arcsec'], flush=True)
    i = np.clip(np.round(TL - DAYS[0] - .5).astype(int), 0, len(DAYS) - 2); cc = (c[i] + c[i + 1]) / 2; n_ = []; wide = no in ('C73', 'C56', 'C79')
    for a, e in mv:
        s = np.linalg.norm(shifted(UL, a, e) - cc, axis=1) * AS; h = np.flatnonzero((s < 4 * sd[i] + 60) & (sd[i] < 3600) & ((EL[:, 0] > 4.5) | (EL[:, 1] >= .95) if wide else True)); n_.append(len(h))
        if not a and not e: H = sorted((round(float(s[k] / 60), 1), str(NL[k]), str(IL[k]), 'r %.1f, error %.1f arcmin' % (RL[k], sd[i[k]] / 60)) for k in h)
    d['own'] = dict(hits=H[:15], n=n_[0], moved=n_[1:]); print(' 1 own day' + (' (q > 4.5 or e > 0.95 only)' if wide else ''), n_[0], H[:6], 'moved', n_[1:], flush=True)
    j = np.clip((qt - DAYS[0]).astype(int), 0, len(DAYS) - 2); f = (qt - DAYS[j])[:, None]; cq = c[j] * (1 - f) + c[j + 1] * f; vq = unit2(c[j][:, None], c[j + 1][:, None])[:, 0]; cnt = []
    for a, e in mv:
        w = shifted(qu, a, e); k = np.flatnonzero((qt > DAYS[0]) & (qt < DAYS[-1]) & (sd[j] < 3600) & (np.linalg.norm(w - cq, axis=1) * AS < 4.5 * sd[j] + 40)); M_ = []; n1 = 0
        if len(k):
            c3 = np.array([A.site(qt[z:z + 1], str(qk[z])[7:10])[0] for z in k]); c1, u1 = where(o, qt[k], c3); xx, dw = off(c1, u1, w[k]); m2, sg = mahal(xx, dw, 1.5 if no != 'C28' and no != 'A9' else 5.); g = m2 < 16; n1 = int(g.sum()); dv = np.hypot(*(qv[k] - vq[k]).T); g &= (qd[k] < .003) | (dv < 3 * (.12 * np.hypot(*vq[k].T) + 1.5 / np.maximum(qd[k], .003))); M_ = [(round(float(m2[z]), 1), str(qk[k[z]]), 'mag %.1f' % qm[k[z]], 'off %.0f"' % np.hypot(*dw[z]), 'error %.0f"' % sg[z], 'motion %.0f %.0f expected %.0f %.0f' % (*qv[k[z]], *vq[k[z]])) for z in np.flatnonzero(g)]
        cnt.append((n1, len(M_)))
        if not a and not e: T1 = sorted(M_)
    d['tracklets'] = dict(region=cnt[0][0], like_motion=cnt[0][1], best=T1[:10], moved=cnt[1:]); print(' 2 tracklets in the region, like motion', cnt[0], T1[:4], 'moved', cnt[1:], flush=True)
    c1, u1 = where(o, pt, po); xx, dw = off(c1, u1, pu); m2, sg = mahal(xx, dw, 15. if no in ('C28', 'A9') else 2.); s = np.hypot(*dw.T); k = np.flatnonzero(m2 < 16); P3 = {}
    for z in k: P3.setdefault((str(pn[z]), str(pf[z])[-60:]), []).append(round(float(s[z]), 1))
    z = np.argsort(s)[:3]; L = [(str(pn[y]), str(pf[y])[-50:], '%.1f arcmin' % (s[y] / 60), 'error %.1f"' % sg[y]) for y in z]; P4 = [(k_[0], k_[1], len(v), min(v)) for k_, v in P3.items()]; P4.sort(key=lambda v: -v[2]); d['places'] = dict(all=len(pt), inside=P4[:12], nearest=L); print(' 3 places of others inside 4 sigma', len(P4), P4[:6], 'nearest', L, flush=True)
    s = dcr(o['y'], EP_); k = np.argsort(s)[:5]; L = [(RP[z][0], RP[z][1], 'D %.3f' % s[z], 'q %.2f e %.3f i %.1f node %.1f peri %.1f' % RP[z][2:]) for z in k]; s = dcr(o['y'], EL[:, :5]); L2 = [(str(NL[z]), str(IL[z]), 'D %.3f' % s[z], 'q %.2f e %.3f i %.1f node %.1f peri %.1f' % tuple(EL[z, :5])) for z in np.argsort(s)[:3]]; d['like'] = L + L2; print(' 4 like orbits', L, '\n   MPCORB and comets', L2, flush=True); json.dump(res, open(D / 'tight2.json', 'w'), indent=0, default=str)
