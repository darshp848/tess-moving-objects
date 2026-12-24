"""Joint fit of RULES-Q.  joint.py SCREEN.json OUT.json [GROUP...] [--only NAME]   One orbit for the published positions (0.5") and nine TESS places per sector (6")."""
import sys, json, pickle, re, time, numpy as np, requests, core
from numba import njit, prange
from concurrent.futures import ProcessPoolExecutor
from core import Set, Frame, fit, off, ranging, unit
W = core.DL.parent / 'work'; (W / 'obs').mkdir(exist_ok=True); PUB = pickle.load(open(W / 'pub.pkl', 'rb'))['pub']; MP = {m[0]: m for m in pickle.load(open(W / 'mpc.pkl', 'rb'))}; TR = json.load(open('../data/tracks.json')); C = dict(np.load('../data/clouds.npz')); GO = json.load(open('../data/ground_orbits.json')); SG, ST = .5, 6.; DEEP = (3000, 15, 300) if '--deep' in sys.argv else (700, 5, 100)        # --deep: more starts and steps for pairs that did not converge
def mpcobs(des):
    f = W / 'obs' / (re.sub(r'\W', '_', des) + '.txt')
    if not f.exists():
        for k in range(5):
            try: r = requests.get('https://data.minorplanetcenter.net/api/get-obs', json={'desigs': [des], 'output_format': ['OBS80']}, headers={'User-Agent': 'research-client'}, timeout=60); r.raise_for_status(); f.write_text(r.json()[0]['OBS80'] or ''); break
            except Exception as e: err = e; time.sleep(2**k)
        else: raise RuntimeError(f'MPC {des}: {err!r}')
    t, o, a, d = [], [], [], []; skip = 0
    for l in f.read_text().splitlines():
        if len(l) < 80 or not l[15:19].strip().isdigit(): continue
        try: jd = np.datetime64(f'{l[15:19]}-{l[20:22]}-{l[23:25]}').astype('datetime64[D]').astype(int) + 2440587.5 + float('0' + l[25:32].strip()); ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1)
        except ValueError: skip += 1; continue
        g = None if l[14] in 'sSvVrRxX' else core.ground(jd, l[77:80])
        if g is None: skip += 1; continue
        t.append(float(core.utc2tdb(jd))); o.append(g[0]); a.append(ra); d.append(de)
    return dict(t=np.array(t), obs=np.array(o), ra=np.array(a), dec=np.array(d)), skip
def tess(g): T = [TR['tracks'][s] for s in TR['groups'][g]]; t = np.concatenate([x['t'] for x in T]); return Set(t, core.tess(t), unit(np.concatenate([x['ra'] for x in T]), np.concatenate([x['dec'] for x in T])), np.full(len(t), ST))
rms = lambda q: float(np.sqrt(np.mean(q**2)))
@njit(parallel=True, cache=True, error_model='numpy')
def many(p1, p2, F, o0, t0, ts, obs, E, N, U, w, P, M, m, sh):
    """m: first m rows are ground. sh: shifts in rad. Returns TESS max, ground rms, chi2, converged of the better start."""
    n = sh.shape[0]; out = np.empty((n, 4))
    for k in prange(n):
        E2, N2, U2 = E.copy(), N.copy(), U.copy()
        for i in range(m, ts.size):
            u = U[i] + sh[k, 0] * E[i] + sh[k, 1] * N[i]; u /= np.sqrt(u @ u); e = np.array([-u[1], u[0], 0.]); e /= np.sqrt(e @ e); U2[i] = u; E2[i] = e; N2[i] = np.cross(u, e)
        bc = np.inf; out[k] = np.nan
        for s in range(2):
            p, c, ok = core.lm((p1 if s == 0 else p2).copy(), F, o0, t0, ts, obs, E2, N2, U2, w, P, M, 40)
            if c < bc:
                bc = c; r = core.resid(p, F, o0, t0, ts, obs, E2, N2, U2, np.ones(ts.size), P, M); x = 0.
                for i in range(m, ts.size): x = max(x, r[2 * i]**2 + r[2 * i + 1]**2)
                out[k, 0] = np.sqrt(x); out[k, 1] = np.sqrt(np.mean(r[:2 * m]**2)); out[k, 2] = c; out[k, 3] = ok
    return out
def pair(a):
    g, name, ctl = a
    try:
        d, skip = (PUB[name], 0) if name[0] != 'M' else mpcobs(name[2:]); n = len(d['t']); R = dict(group=g, name=name, n=n, skipped=skip)
        if n < 3: return {**R, 'verdict': 'NOT DECIDED', 'why': 'fewer than 3 positions'}
        G = Set(d['t'], d['obs'], unit(d['ra'], d['dec']), np.full(n, SG)); T = tess(g); fr = Frame(G); o0 = GO.get(g); st = ranging(G, fr)
        if name in MP: st.append(fr.par(MP[name][9], MP[name][10]))
        X = [(np.array(o0['state']), o0['epoch'])] if o0 else []; Y = C[g]; t0 = float(C[g + '_t0']); j = np.argsort(abs(d['t'] - fr.t0))[0]; tj = d['t'][[0, j, -1]]; oj, uj = d['obs'][[0, j, -1]], G.u[[0, j, -1]]; w = []
        for y in Y[:DEEP[0]]: D = core.look(y, t0, tj, oj, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]; w.append(np.arccos(np.clip((D * uj).sum(1), -1, 1)).max())
        X += [(Y[i], t0) for i in np.argsort(w)[:DEEP[1]]]; cs = [fr.par(x, t) for x, t in X]
        al = fit(G, st + cs, fr, 80); q = np.hypot(*off(al[0], G, fr).T); bad = (q > .5) & (q > 3 * np.sqrt(np.mean(q**2)))
        if bad.any() and (~bad).sum() >= 3: G = G.pick(~bad); al = fit(G, [al[0]] + st, fr, 80)
        S = G + T; jt = fit(S, [al[0]] + cs, fr, DEEP[2]); m = len(G.t); e = off(jt[0], S, fr); ra = rms(off(al[0], G, fr)); rj = rms(e[:m]); tm = float(np.hypot(*e[m:].T).max()); Xj = core.tostate(jt[0], fr.F, fr.o0)
        R.update(dropped=int(bad.sum()), arc_days=float(np.ptp(G.t)), dates=[float(G.t.min()), float(G.t.max())], rms_alone=ra, rms_joint=rj, tess_max=tm, chi2=float(jt[1]), conv=[bool(al[2]), bool(jt[2])], el={k: round(float(v), 4) for k, v in core.elements(Xj, fr.t0).items()}, el_alone={k: round(float(v), 4) for k, v in core.elements(core.tostate(al[0], fr.F, fr.o0), fr.t0).items()}, state=Xj.tolist(), epoch=fr.t0)
        ok = tm < 21 and rj - ra < .15
        if not ok: R['verdict'] = 'DIFFERENT' if jt[2] else 'NOT DECIDED'; R['why'] = '' if jt[2] else 'no convergence'; return R
        if not ctl: R['verdict'] = 'PASSES 1+2'; return R
        rng = np.random.default_rng(7); r = np.radians(np.sqrt(rng.uniform((63 / 3600)**2, .25, 1000))); th = rng.uniform(0, 2 * np.pi, 1000); f = many(jt[0], al[0], fr.F, fr.o0, fr.t0, *S.args(), m, np.stack([r * np.cos(th), r * np.sin(th)], 1))
        p = (f[:, 0] < 21) & (f[:, 1] - ra < .15); as_good = p & (f[:, 2] <= jt[1]); R.update(copies_pass=int(p.sum()), copies_as_good=int(as_good.sum()), copies_conv=int(np.nansum(f[:, 3])), copies_min_chi2=float(np.nanmin(f[:, 2]))); R['verdict'] = 'SAME' if jt[2] and not as_good.any() else 'NOT DECIDED'; R['why'] = '' if R['verdict'] == 'SAME' else f'{as_good.sum()} shifted copies as good' if as_good.any() else 'no convergence'; return R
    except Exception as e: return dict(group=g, name=name, verdict='NOT DECIDED', why='error ' + repr(e)[:200])
def line(r): return f"{r['group']} {r['name']:18s} n {r.get('n')} arc {r.get('arc_days', 0):.0f} d | rms {r.get('rms_alone', -1):.2f} -> {r.get('rms_joint', -1):.2f}\" | TESS max {r.get('tess_max', -1):.0f}\" | chi2 {r.get('chi2', -1):.1f} | {r['verdict']} {r.get('why', '')} | copies pass {r.get('copies_pass')} as good {r.get('copies_as_good')} | {r.get('el')}"
if __name__ == '__main__':
    a = sys.argv[1:]; only = a.pop(a.index('--only') + 1) if '--only' in a else None; a = [x for x in a if x not in ('--only', '--deep')]; J = json.load(open(a[0])); L = [(g, n, False) for g in (a[2:] or J) for n, _ in J[g]['kept'] if not only or only in n]; print(len(L), 'pairs', flush=True); out = []
    with ProcessPoolExecutor(4) as ex:                       # fits first, then the copies one pair at a time on all cores
        for r in ex.map(pair, L): out.append(r); (r['verdict'] != 'DIFFERENT') and print(line(r), flush=True)
    for i, r in enumerate(out):
        if r['verdict'] == 'PASSES 1+2': out[i] = pair((r['group'], r['name'], True)); print(line(out[i]), flush=True)
    json.dump(out, open(a[1], 'w'), indent=0); from collections import Counter; print(Counter(r['verdict'] for r in out)); print('closest of the others:', *[line(r) for r in sorted([r for r in out if r['verdict'] == 'DIFFERENT'], key=lambda r: max(r['tess_max'] / 21, (r['rms_joint'] - r['rms_alone']) / .15))[:3]], sep='\n')
