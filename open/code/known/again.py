"""All 64 signals once more against the repaired lists of reported.py. again.py KNOWNDIR TRACKS.json
A every reported orbit, JPL comet and MPC comet, any e, place along the orbit left free: distance of the curve from the track at mid-sector and difference in motion
B every published place within 75 days of mid-sector against the orbit cloud; places from TESS (C57) as seen from TESS
Same for three moved copies of each track."""
import sys; from cloudfit import *
TR = json.load(open(sys.argv[2])); RP = json.load(open(D / 'reported.json')); OB = [(o['name'], o['src'][-60:], o['q'], o['e'], o['i'], o['node'], o['peri']) for o in RP if o['q'] > 1]
J = json.load(open(D / 'jpl/comets.json'))
for r in J['data']: r = dict(zip(J['fields'], r)); OB.append((r['full_name'].strip(), 'JPL comet', *[float(r[k]) for k in ('q', 'e', 'i', 'om', 'w')]))
for l in open(D / 'mpc/AllCometEls.txt', errors='replace'):
    try: OB.append((l[102:158].strip(), 'MPC comet', float(l[30:39]), float(l[41:49]), float(l[71:79]), float(l[61:69]), float(l[51:59])))
    except ValueError: pass
EL = np.array([o[2:] for o in OB]); print('orbits', len(OB), 'e >= 1:', int((EL[:, 1] >= 1).sum())); q, e = EL[:, 0], EL[:, 1]; i, n, w = np.radians(EL[:, 2:].T); ce, se = np.cos(EPS), np.sin(EPS); rot = lambda v: np.stack([v[:, 0], ce * v[:, 1] - se * v[:, 2], se * v[:, 1] + ce * v[:, 2]], -1)
Pv = rot(np.stack([np.cos(n) * np.cos(w) - np.sin(n) * np.sin(w) * np.cos(i), np.sin(n) * np.cos(w) + np.cos(n) * np.sin(w) * np.cos(i), np.sin(w) * np.sin(i)], -1)); Qv = rot(np.stack([-np.cos(n) * np.sin(w) - np.sin(n) * np.cos(w) * np.cos(i), -np.sin(n) * np.sin(w) + np.cos(n) * np.cos(w) * np.cos(i), np.cos(w) * np.sin(i)], -1))
pp = q * (1 + e); fan = lambda X_: np.where(e[:, None] < 1, np.pi * X_, np.arccos(np.clip(-1 / np.maximum(e, 1), -1, 1))[:, None] * .995 * X_); NU = fan(np.linspace(-1, 1, 1441)); NC = fan(np.linspace(-1, 1, 181))
def curve(ob, vo, u, mo):
    """sep (deg) and relative motion difference of every orbit: ob, vo observer (heliocentric), u direction, mo motion of the track (rad/day vector)"""
    s = np.full(len(OB), 99.); dm = np.full(len(OB), 9.); rr = np.zeros(len(OB))
    r = pp[:, None] / (1 + e[:, None] * np.cos(NC)); ok = (r > 0) & (r < 300); P_ = np.where(ok, r, 300.)[..., None] * (np.cos(NC)[..., None] * Pv[:, None] + np.sin(NC)[..., None] * Qv[:, None]) - ob; c0 = np.where(ok, (P_ @ u) / np.linalg.norm(P_, axis=-1), -1.).max(1); G_ = np.flatnonzero(c0 > np.cos(np.radians(9)))      # coarse steps of 2 deg first
    for a in range(0, len(G_), 1500):
        k = G_[a:a + 1500]; nu = NU[k]; r = pp[k, None] / (1 + e[k, None] * np.cos(nu)); ok = (r > 0) & (r < 300); r = np.where(ok, r, 300.); P_ = r[..., None] * (np.cos(nu)[..., None] * Pv[k, None] + np.sin(nu)[..., None] * Qv[k, None]) - ob; P_ /= np.linalg.norm(P_, axis=-1)[..., None]; A0, A1 = P_[:, :-1], P_[:, 1:]; d = A1 - A0; f = np.clip(((u - A0) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-20), 0, 1); g = np.linalg.norm(A0 + f[..., None] * d - u, axis=-1); g = np.where(ok[:, 1:] & ok[:, :-1], g, 9.)
        # several passes of the curve near the place are possible: take the one with the best motion among those within 0.2 deg of the closest
        h = np.sqrt(K2 / pp[k])[:, None]; nm = (nu[:, :-1] + f * (nu[:, 1:] - nu[:, :-1])); rm = pp[k, None] / (1 + e[k, None] * np.cos(nm)); near = g < g.min(1)[:, None] + .0035; I_, J_ = np.nonzero(near & (g < .02)); sc = np.full(len(g), 9e9); s[k] = np.degrees(g.min(1)); dm[k] = 9.; rr[k] = 0
        if len(I_):
            V = h[I_] * (-np.sin(nm[I_, J_])[:, None] * Pv[k][I_] + (e[k][I_] + np.cos(nm[I_, J_]))[:, None] * Qv[k][I_]); R3 = rm[I_, J_][:, None] * (np.cos(nm[I_, J_])[:, None] * Pv[k][I_] + np.sin(nm[I_, J_])[:, None] * Qv[k][I_]); L = R3 - ob; dl = np.linalg.norm(L, axis=1)[:, None]; y = L / dl; Vr = V - vo; m = (Vr - (Vr * y).sum(1)[:, None] * y) / dl; z = np.linalg.norm(m - mo, axis=1) / np.linalg.norm(mo); t_ = np.hypot(np.degrees(g[I_, J_]) / .05, z / .05)
            ord_ = np.lexsort((t_, I_)); ord_ = ord_[np.r_[True, I_[ord_][1:] != I_[ord_][:-1]]]
            for c in ord_: c_ = I_[c]; s[k[c_]] = np.degrees(g[I_[c], J_[c]]); dm[k[c_]] = z[c]; rr[k[c_]] = rm[I_[c], J_[c]]
    return s, dm, rr
Q = np.load(D / 'places.npz'); pt = Q['t'] + 69.2 / 86400; pu = A.uv(Q['ra'], Q['de']); ps = Q['st']; po = np.zeros((len(pt), 3)); inside = (pt > TESS[0, 0]) & (pt < TESS[-1, 0])
for c in np.unique(ps):
    k = ps == c; po[k] = A.site(pt[k], c)
    if c == 'C57': k &= inside; po[k] = np.stack([np.interp(pt[k], TESS[:, 0], TESS[:, j]) for j in (1, 2, 3)], 1) - A.S[0, 10].compute(pt[k]).T / A.AU
out = {}; rg = np.random.default_rng(12); cA = np.zeros((4, 2), int); cB = np.zeros(4, int)
for o in TR:
    for m in range(4):
        T_ = json.loads(json.dumps(o)); a, s0 = rg.uniform(0, 2 * np.pi), rg.uniform(.7, 3)
        if m: T_['track']['dec'] = (np.array(o['track']['dec']) + s0 * np.sin(a)).tolist(); T_['track']['ra'] = (np.array(o['track']['ra']) + s0 * np.cos(a) / np.cos(np.radians(o['track']['dec'][4]))).tolist()
        cl = cloud.Cloud(o['no'], n=1000, span=5, track=T_) if m < 2 else None; F = Fit(cl if cl else type('X', (), dict(o=T_, m=cloud.M(o['sector'], T_['track']), sig=12.))()); u = F.U; tt = F.t; mo = np.polyfit(tt - tt[4], u, 2)[1]; vo = np.polyfit(tt - tt[4], F.O, 3)[2]; s, dm, rr = curve(F.O[4], vo, u[4] / np.linalg.norm(u[4]), mo); k = np.flatnonzero((s < .1) & (dm < .08)); k = k[np.argsort(np.hypot(s[k] / .03, dm[k] / .03))]; tight = (s < .02) & (dm < .04); L = [(OB[z][0], OB[z][1], round(float(s[z]) * 3600), round(float(dm[z]), 3), 'q %.2f e %.3f i %.1f' % OB[z][2:5], 'r %.1f' % rr[z]) for z in k]; cA[m] += [len(k), int(tight.sum())]
        if m < 2:
            H = cl.S['helio'].copy(); j = np.asarray(cl.S['jd']) * np.ones(len(H)); of = np.round(j - G0) - (j - G0); H = np.ascontiguousarray(H)
            for z in range(len(H)): drift(H[z], of[z])
            t0 = int((tt[4] - G0) // 32); tg = TG[t0 - 3:t0 + 5]; S = propagate(H, j + of, G0, .5, T, gm, tg, np.full(len(H), 4, np.int64)).astype(float); z = np.flatnonzero(abs(pt - tt[4]) < 75); z = z[np.linalg.norm(pu[z] - u[4], axis=1) < .12]; N = []
            if len(z): v = seen(S, tg, pt[z], po[z], G0)[..., :3]; g = np.linalg.norm(v - pu[z][:, None], axis=-1).min(1) * AS; N = sorted((round(float(g[x]), 1), str(Q['name'][z[x]]), str(ps[z[x]]), round(float(pt[z[x]] - tt[4]), 1), str(Q['src'][z[x]])[-60:]) for x in np.flatnonzero(g < 60))
            cB[m] += len({x[1] for x in N}); 
        if m == 0: out[o['no']] = dict(curves=L[:12], n_curves=len(L), places=N[:12]); print(o['no'], 'A', L[:5], '| B', N[:4], flush=True)
print('A signals, then three moved sets: within 0.1 deg and 8%; within 72 arcsec and 4%', cA.tolist()); print('B signals, moved: objects with a place within 60 arcsec', cB[:2].tolist()); out['counts'] = dict(curves=cA.tolist(), places=cB[:2].tolist()); json.dump(out, open(D / 'again.json', 'w'), indent=0)
