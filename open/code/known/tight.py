"""The three signals seen again, with tight orbits, against every list on the dates of the lists. tight.py KNOWNDIR TRACKS.json WORKDIR
Orbit: planets included, all ground places of final_A33/34/35.json (rms, at least 0.1 arcsec) and the TESS track (30 arcsec per point). 60 draws of its covariance give the error on any date.
1 every orbit of MPCORB and every JPL comet at its own last (comets: also first) day of observation; 2 the whole isolated tracklet file, 1995 to 2026, with 20 moved copies; 3 every published place of OrbitSift and SkyDex;
4 orbits of like shape (Southworth-Hawkins D) in MPCORB, JPL and MPC comets, reported lists; 5 JPL sb_ident at two dates."""
import sys; from cloudfit import *; import cloud, datetime as dt, urllib.request, urllib.parse, gzip
TR = {o['no']: o for o in json.load(open(sys.argv[2]))}; W = sys.argv[3]; iso = lambda s: (lambda x: x.toordinal() + 1721424.5 + (x.hour + x.minute / 60 + (x.second + x.microsecond / 1e6) / 3600) / 24)(dt.datetime.fromisoformat(s.rstrip('Z')[:26])); UT = 69.18 / 86400
DAYS = np.arange(2451200.5, 2461440.5, 1.)
@nb.njit(cache=True)
def own(Y, ep, tl, T, gm, g0, rl):
    """heliocentric state of every orbit at its own day tl"""
    O = np.zeros_like(Y)
    for i in range(len(Y)):
        y = Y[i].copy(); t = ep[i]; st = 1. if rl[i] < 1.7 else 4.; s = 1. if tl[i] > t else -1.
        while (tl[i] - t) * s > 1e-6:
            h = min(st, (tl[i] - t) * s) * s; drift(y, h / 2); k = int(round((t + h / 2 - g0) * 2))
            if 0 <= k < len(T): kick(y, T[k], gm, h)
            drift(y, h / 2); t += h
        O[i] = y
    return O
def lists():
    f = D / 'own_dates.npz'
    if f.exists(): z = np.load(f); return z['t'], z['u'], z['r'], z['name'], z['info'], z['el']
    nm, info, el, Tl = [], [], [], []; E_ = {}
    for l in gzip.open(D / 'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1'):
        if len(l) < 202: continue
        try:
            e, a = float(l[70:79]), float(l[92:103]); p = l[20:25]
            if p not in E_: E_[p] = dt.date({'I': 18, 'J': 19, 'K': 20}[p[0]] * 100 + int(p[1:3]), A.B62[p[3]], A.B62[p[4]]).toordinal() + 1721424.5
            tl = dt.date(int(l[194:198]), int(l[198:200]), int(l[200:202])).toordinal() + 1721425.
            if e >= 1 or tl < 2451300: continue
            el.append((a * (1 - e), e, float(l[59:68]), float(l[48:57]), float(l[37:46]), ((float(l[26:35]) + 180) % 360 - 180) * np.pi / 180 / (np.sqrt(K2) / a**1.5), E_[p])); nm.append(l[166:194].strip()); info.append('arc %s U%s H %s' % (l[127:136].strip(), l[105], l[8:13].strip())); Tl.append(tl)
        except (ValueError, KeyError): continue
    J = json.load(open(D / 'jpl/comets.json')); F_ = {k: i for i, k in enumerate(J['fields'])}
    for r in J['data']:
        g = lambda k: r[F_[k]]
        try:
            v = [float(g(k)) for k in ('q', 'e', 'i', 'om', 'w', 'epoch', 'tp')]
            for k in ('first_obs', 'last_obs'):
                tl = dt.date.fromisoformat(g(k)).toordinal() + 1721425.
                if tl > 2451300 and abs(v[5] - tl) < 60000: el.append((*v[:5], v[5] - v[6], v[5])); nm.append(g('full_name').strip()); info.append('comet %s..%s' % (g('first_obs'), g('last_obs'))); Tl.append(tl)
        except (TypeError, ValueError): continue
    el = np.array(el); Tl = np.array(Tl); ep = el[:, 6]; q = el[:, 0]; Y = elements_to_state(q, el[:, 1], *np.radians(el[:, 2:5].T), el[:, 5]); t0 = time.time(); print(len(Y), 'orbits', flush=True); O = np.zeros_like(Y)
    for i in range(0, len(Y), 200000): O[i:i + 200000] = own(Y[i:i + 200000], ep[i:i + 200000], Tl[i:i + 200000], T, gm, G0, q[i:i + 200000]); print(i, '%.0fs' % (time.time() - t0), flush=True)
    ud, iv_ = np.unique(Tl, return_inverse=True); eo = A.earth(ud)[iv_]; d = O[:, :3] - eo; dl = np.linalg.norm(d, axis=1); d = d - O[:, 3:] * (dl / C)[:, None]; u = d / np.linalg.norm(d, axis=1)[:, None]; np.savez(f, t=Tl, u=u.astype(np.float32), r=np.linalg.norm(O[:, :3], axis=1), name=np.array(nm), info=np.array(info), el=el); return lists()
def orbit_of(no, nm):
    J = json.load(open(f'{W}/final_{nm}.json')); J = [j for j in J if isinstance(j, dict) and 'ra_deg' in j]; J.sort(key=lambda j: j['utc_mid']); t = np.array([iso(j['utc_mid']) for j in J]) + UT; R_ = np.c_[t, A.uv(np.array([j['ra_deg'] for j in J]), np.array([j['dec_deg'] for j in J])), np.array([A.site(t[k:k + 1], j['stn'])[0] for k, j in enumerate(J)]), [max(.1, j['rms_ra']) for j in J]]
    cl = cloud.Cloud(no, n=1500, span=5, track=TR[no]); F = Fit(cl); F.sig = np.full(9, 30.); q = np.argsort(cl.p[:, 4]); f = F.run(R_, [cl.p[q[k]] for k in (75, 400, 750, 1100, 1425)]); p = f.pop('best'); st = lambda p: (lambda X, V: (np.r_[X[0], V[0]], 2457000 + cl.m.t0 - np.linalg.norm(X[0] - cl.m.R0) / C))(*cl.m.state(p[None])); y, ep = st(p)
    tt = np.r_[F.t, t]; OO = np.r_[F.O, R_[:, 4:7]]; ee = np.r_[F.sig, R_[:, 7]]; o = np.argsort(tt); tt, OO, ee = tt[o], OO[o], ee[o]; pr = lambda y: model(y, ep, tt, OO, T, gm, G0, 4.); sc = np.r_[np.full(3, 1e-5), np.full(3, 1e-8)]; Jm = np.array([((pr(y + np.eye(6)[k] * sc) - pr(y - np.eye(6)[k] * sc)) / 2 * AS / ee[:, None]).ravel() for k in range(6)]).T; cv = np.linalg.inv(Jm.T @ Jm); L = np.linalg.cholesky(cv + 1e-12 * np.eye(6) * np.trace(cv)); dr = y + (np.random.default_rng(2).normal(size=(60, 6)) @ L.T) * sc
    return dict(no=no, nm=nm, fit=f, y=y, ep=ep, R=R_, F=F, p=p, dates=[(j['utc_mid'][:10], j['ra_deg'], j['dec_deg'], j['utc_mid']) for j in J], tab=tables(np.r_[y[None], dr], ep))
def tables(Y, ep):
    Y = np.ascontiguousarray(Y).copy(); of = round(ep - G0) - (ep - G0)
    for k in range(len(Y)): drift(Y[k], of)
    return propagate(Y, np.full(len(Y), ep + of), G0, .5, T, gm, TG, np.full(len(Y), 4, np.int64)).astype(float)
def where(o, t, O): u = seen(o['tab'], TG, t, O, G0)[..., :3]; return u[:, 0], u
def off(c, u, w):
    E, N = basis(c); du = u - c[:, None]; x = np.stack([(du * E[:, None]).sum(-1), (du * N[:, None]).sum(-1)], -1)[:, 1:] * AS; dw = np.stack([((w - c) * E).sum(1), ((w - c) * N).sum(1)], -1) * AS; return x, dw
def mahal(x, dw, s): S2 = np.einsum('nki,nkj->nij', x, x) / x.shape[1] + np.eye(2) * s * s; return np.einsum('ni,ni->n', dw, np.linalg.solve(S2, dw[..., None])[..., 0]), np.sqrt(np.trace(S2, axis1=1, axis2=2))
def shifted(u, a, d):
    if not a and not d: return u
    de = np.degrees(np.arcsin(np.clip(u[:, 2], -1, 1))) + d; ra = np.degrees(np.arctan2(u[:, 1], u[:, 0])) + a / np.cos(np.radians(np.clip(de, -80, 80))); return A.uv(ra, de)
def joint(o, X): r = o['F'].run(np.concatenate([o['R'], X]), [o['p']]); r.pop('best', None); return r
def mpcdate(j): return (dt.date.fromordinal(int(j - 1721424.5))).isoformat()
def main():
    res = {}; TL, UL, RL, NL, IL, EL = lists(); Q = np.load(D / 'itf_all.npz'); qk, qt, qd, qn, qm = Q['key'], Q['t'], Q['dt'], Q['n'], Q['mag']; qu = A.uv(Q['ra'], Q['dec']); qv = np.stack([Q['vx'], Q['vy']], 1); print('tracklets', len(qt), mpcdate(qt.min()), mpcdate(qt.max()), flush=True)
    EN = A.earth(DAYS); rg = np.random.default_rng(5); mv = [(0., 0.)] + [(s * np.cos(a), s * np.sin(a)) for s, a in zip(rg.uniform(.5, 3, 20), rg.uniform(0, 2 * np.pi, 20))]
    G = {}
    for f in sorted(A.glob.glob(str(D / 'gct/x/anc/*.psv'))): A.table(open(f, errors='replace').read(), '|', 'OrbitSift', G)
    B = str(D / 'skydex/findings')
    for f in A.glob.glob(B + '/**/*', recursive=True):
        if A.re.search(r'\.(csv|psv|tsv)$', f) and os.path.getsize(f) < 3e7: A.table(open(f, errors='replace').read(), '|' if f.endswith('psv') else '\t' if f.endswith('tsv') else ',', f[len(B) + 1:], G)
    PL = [(x[0] + UT, x[1], x[2], x[3], k[0][:70] + ' ' + k[1]) for k, v in G.items() for x in v if 2451300 < x[0] < 2461440]; pt = np.array([x[0] for x in PL]); pu = A.uv(np.array([x[1] for x in PL]), np.array([x[2] for x in PL])); po = np.zeros((len(PL), 3)); st_ = np.array([x[3] for x in PL])
    for s in np.unique(st_): k = st_ == s; po[k] = A.site(pt[k], s)
    for no, nm in (('C73', 'A34'), ('C17', 'A33'), ('C76', 'A35')):
        o = orbit_of(no, nm); d = res[no] = dict(name=nm, fit=o['fit'], helio_state=o['y'].tolist(), epoch=o['ep']); print('\n==', no, nm, len(o['R']), 'places', o['dates'][0][0], o['dates'][-1][0], o['fit'], flush=True)
        ds = np.array([dt.date(y, 7, 1).toordinal() + 1721425. for y in range(2000, 2027)]); c, u = where(o, ds, A.earth(ds)); x, _ = off(c, u, c); print(' error in arcsec on 1 July', {y: round(float(np.sqrt((x[i]**2).sum(-1).mean())), 1) for i, y in enumerate(range(2000, 2027))})
        cd_, ud = where(o, DAYS, EN); xd, _ = off(cd_, ud, cd_); sd = np.sqrt((xd**2).sum(-1).mean(1))
        # 1 own dates
        i = np.round(TL - DAYS[0] - .5).astype(int); ok = (i >= 0) & (i < len(DAYS) - 1); cc = np.where(ok[:, None], (cd_[np.clip(i, 0, len(DAYS) - 2)] + cd_[np.clip(i, 0, len(DAYS) - 2) + 1]) / 2, 9.); ss = sd[np.clip(i, 0, len(DAYS) - 1)]; n_ = []
        for a, e in mv:
            s = np.linalg.norm(shifted(UL, a, e) - cc, axis=1) * AS; h = s < 4 * ss + 60; n_.append(int(h.sum()))
            if not a and not e:
                far = np.argsort(np.where(EL[:, 0] > 4, s, 9e9))[:4]; best = np.argsort(s)[:4]; L = [(str(NL[k]), str(IL[k]), mpcdate(TL[k]), 'off %.1f arcmin, r %.1f a %.1f e %.2f i %.1f' % (s[k] / 60, RL[k], EL[k, 0] / (1 - EL[k, 1]) if EL[k, 1] < 1 else np.inf, EL[k, 1], EL[k, 2]), 'our error %.1f arcsec' % ss[k]) for k in (*best, *far)]; hits = [(str(NL[k]), str(IL[k]), round(float(s[k]), 0), round(float(ss[k]), 0)) for k in np.flatnonzero(h)]
        print(' 1 orbits on their own last day: within 4 sigma + 60":', hits, 'moved copies', n_[1:], '\n   nearest', L[:4], '\n   nearest with q > 4', L[4:], flush=True); d['own_dates'] = dict(hits=hits, moved=n_[1:], nearest=L)
        # 2 tracklets
        j = np.clip(((qt - DAYS[0])).astype(int), 0, len(DAYS) - 2); f = (qt - DAYS[j])[:, None]; cq = cd_[j] * (1 - f) + cd_[j + 1] * f; sq = sd[j]; ok = (qt > DAYS[0]) & (qt < DAYS[-1]); cnt = []
        for m, (a, e) in enumerate(mv):
            w = shifted(qu, a, e); k = np.flatnonzero(ok & (np.linalg.norm(w - cq, axis=1) * AS < 4.5 * sq + 40)); H = []; near_ = 0
            if len(k):
                O_ = np.array([A.site(qt[z:z + 1], str(qk[z])[7:10])[0] for z in k]); c, u = where(o, qt[k], O_); x, dw = off(c, u, w[k]); m2, sg = mahal(x, dw, 1.5); c2, _ = where(o, qt[k] + np.maximum(qd[k], .02), O_ + (A.earth(qt[k] + np.maximum(qd[k], .02)) - A.earth(qt[k])))
                vv = unit2(c[:, None], c2[:, None])[:, 0] / np.maximum(qd[k], .02)[:, None]
                for g in np.flatnonzero(m2 < 20):
                    z = k[g]; near_ += 1; dv = np.hypot(*(qv[z] - vv[g])) if qd[z] > .003 else 0.; lim = .1 * np.hypot(*vv[g]) + 1.5 / max(qd[z], .003)
                    if dv > 3 * lim: continue
                    u0 = w[z]; X = [[qt[z], *u0, *O_[g], .7]]
                    if qd[z] > .003: E, N = basis(u0[None]); u1 = u0 + (E[0] * qv[z, 0] + N[0] * qv[z, 1]) * qd[z] / AS; X.append([qt[z] + qd[z], *(u1 / np.linalg.norm(u1)), *A.site(qt[z:z + 1] + qd[z], str(qk[z])[7:10])[0], .7])
                    r = joint(o, np.array(X)); H.append((r['chi2'], r['p'], str(qk[z]), 'mag %.1f n %d' % (qm[z], qn[z]), 'off %.0f %.0f sigma %.0f' % (*dw[g], sg[g]), 'motion %.0f %.0f expected %.0f %.0f' % (*qv[z], *vv[g])))
            H.sort(); good = [h for h in H if h[1] > .001]; cnt.append((near_, len(H), len(good)))
            if m == 0: print(' 2 tracklets in the region, with like motion, with a joint orbit (chance over 0.001):', cnt[0], H[:6], flush=True); d['tracklets'] = dict(counts=cnt[0], best=H[:10])
        print('   moved copies', cnt[1:], flush=True); d['tracklets']['moved'] = cnt[1:]
        # 3 places of others
        c, u = where(o, pt, po); x, dw = off(c, u, pu); m2, sg = mahal(x, dw, 2.); s = np.hypot(*dw.T); k = np.argsort(s)[:4]; L = [(PL[z][4], mpcdate(PL[z][0]), 'off %.1f arcmin' % (s[z] / 60), 'our error %.1f arcsec' % sg[z]) for z in k]; h = [(PL[z][4], round(float(s[z]), 1), round(float(sg[z]), 1)) for z in np.flatnonzero(m2 < 16)]; print(' 3 places of others', len(PL), 'inside 4 sigma', h[:6], 'nearest', L, flush=True); d['others'] = dict(places=len(PL), inside=h[:20], nearest=L)
        # 4 like orbits
        X, V = o['y'][:3], o['y'][3:]; er = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]]); X, V = er @ X, er @ V; Lz = np.cross(X, V); ev = np.cross(V, Lz) / K2 - X / np.linalg.norm(X); e0 = np.linalg.norm(ev); h0 = Lz / np.linalg.norm(Lz); q0 = Lz @ Lz / K2 / (1 + e0); P0 = ev / e0; pl = 1 / np.radians(20)
        def dcr(q, e, i, O, w): i, O, w = map(np.radians, (i, O, w)); h = np.stack([np.sin(i) * np.sin(O), -np.sin(i) * np.cos(O), np.cos(i)], -1); P_ = np.stack([np.cos(O) * np.cos(w) - np.sin(O) * np.sin(w) * np.cos(i), np.sin(O) * np.cos(w) + np.cos(O) * np.sin(w) * np.cos(i), np.sin(w) * np.sin(i)], -1); ec = .5 * (e + e0); return np.sqrt((e - e0)**2 + (np.log(q / q0))**2 + (2 - 2 * h @ h0) + ec**2 * (2 - 2 * np.clip(P_ @ P0, -1, 1)))
        s = dcr(*EL[:, :5].T); k = np.argsort(s)[:8]; L = [(str(NL[z]), str(IL[z]), 'D %.2f' % s[z], 'q %.2f e %.2f i %.1f node %.1f peri %.1f' % tuple(EL[z, :5])) for z in k]; SP = [z for z in json.load(open(D / 'supp.json')) if z['a'] and 0 <= z['e'] < 1]; s = dcr(*np.array([(z['a'] * (1 - z['e']), z['e'], z['i'], z['node'], z['peri']) for z in SP]).T); L2 = [(SP[z]['name'], SP[z]['src'][:40], 'D %.2f' % s[z], 'q %.2f e %.2f i %.1f node %.1f peri %.1f' % (SP[z]['a'] * (1 - SP[z]['e']), SP[z]['e'], SP[z]['i'], SP[z]['node'], SP[z]['peri'])) for z in np.argsort(s)[:3]]
        MC = []
        for l in open(D / 'mpc/AllCometEls.txt', errors='replace'):
            try: MC.append((l[102:158].strip(), float(l[30:39]), float(l[41:49]), float(l[71:79]), float(l[61:69]), float(l[51:59])))
            except ValueError: pass
        s = dcr(*np.array([m[1:] for m in MC]).T); L3 = [(MC[z][0], 'D %.2f' % s[z], 'q %.2f e %.2f i %.1f node %.1f peri %.1f' % MC[z][1:]) for z in np.argsort(s)[:3]]; print(' 4 like orbits', L, '\n   reported', L2, '\n   MPC comets', len(MC), L3, flush=True); d['like_orbits'] = dict(catalogue=L, reported=L2, mpc_comets=L3)
        # 5 JPL
        d['jpl'] = []
        for z in (o['dates'][0], o['dates'][-1]):
            g = lambda v: '%s%02d-%02d-%05.2f' % ('M' if v < 0 else '', int(abs(v)), int(abs(v) * 60 % 60), abs(v) * 3600 % 60); h = z[1] / 15; q = {'mpc-code': '807', 'obs-time': z[3][:19].replace('T', '_'), 'fov-ra-center': '%02d-%02d-%05.2f' % (int(h), int(h * 60 % 60), h * 3600 % 60), 'fov-dec-center': g(z[2]), 'fov-ra-hwidth': .1 / np.cos(np.radians(z[2])), 'fov-dec-hwidth': .1, 'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false'}
            for t_ in range(3):
                try: a = json.load(urllib.request.urlopen(urllib.request.Request('https://ssd-api.jpl.nasa.gov/sb_ident.api?' + urllib.parse.urlencode(q), headers={'User-Agent': 'python-urllib'}), timeout=100)); break
                except Exception as e_: a = dict(error=repr(e_)[:150]); time.sleep(5)
            r = sorted(a.get('data_second_pass', []), key=lambda v: abs(float(v[5])))[:4]; d['jpl'].append(dict(date=z[3], n=a.get('n_second_pass'), error=a.get('error') or a.get('message') or a.get('warning'), fields=a.get('fields_second'), nearest=r)); print(' 5 JPL', z[0], a.get('n_second_pass'), a.get('error') or a.get('message') or a.get('warning'), [v[:7] for v in r], flush=True)
        json.dump(res, open(D / 'tight.json', 'w'), indent=0, default=str)
if __name__ == '__main__': main()
