"""Known answers for the wide screen: known objects cut down to what we have of A34. known_loose.py UNN.npz CMT.npz POSITIONS_OUT.json ORBITS_OUT.json
Fixed seed. Three unnumbered objects of the MPC file with a over 6 au, q 4.3 to 8 au and four or more oppositions, and two comets with q 4 to 7 au. "Ours": 5 or 6 real positions on 3 nights within 9 days, 0.2 arcsec each, and a made track like
the one of TESS: nine points over 25 days, its middle 57 days before, from the listed orbit, moved as a whole by a random error of 10 arcsec per axis. Everything else of the object is hidden from the fit."""
import sys, gzip, json, datetime as dt, numpy as np, core, screen_orb as so
from mine import ours; from core import Set, unit
rng = np.random.default_rng(20261226); T = []
for l in gzip.open(core.DL / 'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1'):
    if len(l) < 200 or len(l[:7].strip()) != 7: continue
    try: a, e, o = float(l[92:103]), float(l[70:79]), int(l[123:126])
    except ValueError: continue
    if a > 6 and 4.3 < a * (1 - e) < 8 and o >= 4: n = float(l[80:91]); ep = so.ej(l[20:25]); T.append((l[:7], a * (1 - e), e, float(l[59:68]), float(l[48:57]), float(l[37:46]), ep - ((float(l[26:35]) + 180) % 360 - 180) / n, ep, 'unn', l[166:194].strip()))
for l in open(core.DL / 'mpc/AllCometEls.txt', encoding='latin1'):
    try: q = float(l[30:39]); tp = so.J(l[14:18], l[19:21], l[22:29]); ep = so.J(l[81:85], l[85:87], l[87:89])
    except ValueError: continue
    if 4 < q < 7 and tp > 2456000 and ep > 2456000: T.append((l[:12].strip(), q, float(l[41:49]), float(l[71:79]), float(l[61:69]), float(l[51:59]), tp, ep, 'cmt', l[102:158].strip()))
V = np.array([t[1:8] for t in T]); q, e, i, om, w, tp, ep = V.T; _, ST = so.places(q, e, *map(np.radians, (i, om, w)), tp, ep, np.full((len(T), 3), np.nan), np.zeros((len(T), 3, 3)), so.Q, core.P, core.MASS, core.TG)
Z = {k: np.load(f) for k, f in (('unn', sys.argv[1]), ('cmt', sys.argv[2]))}; Z = {k: {x: z[x] for x in ('jd', 'ra', 'dec', 'stn', 'key')} for k, z in Z.items()}; K = {k: np.char.strip(np.ascontiguousarray(z['key']).view('S12').ravel()) for k, z in Z.items()}; P = {}; O = {}; got = dict(unn=0, cmt=0); iso = lambda j: (dt.datetime(1970, 1, 1) + dt.timedelta(days=j - 2440587.5)).isoformat() + 'Z'
print('to choose from', sum(t[8] == 'unn' for t in T), sum(t[8] == 'cmt' for t in T))
for c in rng.permutation(len(T)):
    t = T[c]; kd = t[8]
    if got[kd] >= dict(unn=3, cmt=2)[kd]: continue
    z = Z[kd]; m = np.flatnonzero(K[kd] == t[0].encode()) if kd == 'unn' else np.flatnonzero(np.char.find(K[kd], t[0].encode()) >= 0)
    if len(m) < 40: continue
    j = z['jd'][m]; m = m[np.argsort(j)]; j = z['jd'][m]; st = [x.tobytes().decode('latin1') for x in z['stn'][m]]; ok = np.array([s in core._OBS and s not in ('C51', 'C57', '250') for s in st]); F0 = core.TG + round(ep[c] - core.TG); best = None
    u = unit(z['ra'][m], z['dec'][m]); tt = core.utc2tdb(j); ob = np.array([core.ground(a, s)[0] if g else core.earth(np.array([a]))[0] for a, s, g in zip(j, st, ok)]); D = core.look(ST[c], F0, tt, ob, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; miss = np.linalg.norm(u - D, axis=1) * core.AS
    if np.median(miss[j > 2457400]) > 1.5 if (j > 2457400).any() else True: continue
    for a in rng.permutation(np.arange(2457400., 2460900., 4)):
        g = np.flatnonzero(ok & (j >= a) & (j < a + 9) & (miss < 1.5)); nt = np.floor(j[g] - .2)
        if len(set(nt)) < 3 or np.ptp(j[g]) < 6: continue
        n3 = sorted(set(nt)); n3 = [n3[0], n3[len(n3) // 2], n3[-1]]; s = np.concatenate([g[nt == x][[0, -1]] if (nt == x).sum() > 1 else g[nt == x] for x in n3])
        if len(s) >= 5: best = s; break
    if best is None: continue
    s = best; t0 = tt[s[0]] - 57 + np.linspace(-12.5, 12.5, 9); E0 = core.earth(t0); X = core.look(ST[c], F0, t0, E0, core.P, core.MASS); X /= np.linalg.norm(X, axis=1)[:, None]; e1 = rng.normal(0, 10, 2); nm = t[9]; ra = np.degrees(np.arctan2(X[:, 1], X[:, 0])) % 360; de = np.degrees(np.arcsin(X[:, 2]))
    P[nm] = dict(packed=t[0], list=kd, positions=[dict(stn=st[x], utc_mid=iso(j[x]), ra_deg=float(z['ra'][m[x]]), dec_deg=float(z['dec'][m[x]]), rms_ra=.2, rms_dec=.2) for x in s], track=[[float(a), float(b + e1[0] / 3600 / np.cos(np.radians(d))), float(d + e1[1] / 3600)] for a, b, d in zip(t0, ra, de)])
    from mine import data
    S, n = data(nm, P); fr = core.Frame(ours.ground(P[nm]['positions'])); r = ours.solve(S, None, fr); o = ours.pack(nm, S, *r, n); P[nm]['all_nights_since_1965'] = len(set(np.floor(j[j > 2438761.5]))); got[kd] += 1; O[nm] = o; pl = {y: round(ours.place(o, 2451545 + (y - 2000) * 365.25)[0]['long']) for y in (2000, 2010, 2017, 2021, 2026)}
    print(nm, '| used', n, 'from', P[nm]['positions'][0]['utc_mid'][:10], 'to', P[nm]['positions'][-1]['utc_mid'][:10], '| chi2 %.1f' % o['chi2'], o['converged'], '| fitted a %.2f e %.3f i %.2f q %.2f r %.1f' % tuple(o['el'][x] for x in ('a', 'e', 'i', 'q', 'r')), '| listed a %.2f e %.3f i %.2f q %.2f' % (q[c] / (1 - e[c]), e[c], i[c], q[c]), '| all positions', len(j), '| 1 sigma long', pl, flush=True)
    if got == dict(unn=3, cmt=2): break
json.dump(P, open(sys.argv[3], 'w')); json.dump(O, open(sys.argv[4], 'w'))
