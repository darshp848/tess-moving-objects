"""Link every pair of peaks from different sectors, with the chance counts of PROTOCOL-P.md.
python tools/p/link_all.py OUT.json [procs] [shifts]"""
import json, sys, time, re, csv, io, pickle
from multiprocessing import Pool
import numpy as np
import lite, desk
from lite import link, known, git
ZMIN = 6.5; ZONE = 7.0        # at least one peak of a pair must reach ZONE (PROTOCOL-P, 17:39 UTC)


def known_files():
    """{(field, mode): [(x, y, name)]} from *_known.json of all branches, class MATCH only."""
    out = {}; seen = set()
    for b in lite.branches():
        for l in git('ls-tree', '-r', b, 'results').splitlines():
            m = re.search(r'(s\d{4}_\d_\d)(_slow)?_known\.json$', l); sha = l.split()[2]
            if not m or sha in seen: continue
            seen.add(sha)
            try: J = json.loads(git('cat-file', '-p', sha))
            except Exception: continue
            for q in J.get('fwd', []) if isinstance(J, dict) else []:
                n = [str(k['name']).strip() for k in q.get('objects', []) if k.get('cls') == 'MATCH']
                if n and 'x' in q: out.setdefault((m[1], 'slow' if m[2] else 'fast'), []).append((q['x'], q['y'], n[0]))
    t = git('show', 'origin/known-desk:KNOWN.csv')
    for r in csv.DictReader(io.StringIO(t)) if t else []:
        try:
            if re.search(r'\bmatch\b', (r.get('how_sure') or r.get('sure') or '').lower()):
                f = re.findall(r'\d+', r['field']); out.setdefault((f's{int(f[0]):04}_{f[1]}_{f[2]}', 'slow' if 'slow' in r['range'] else 'fast'), []).append((float(r['x']), float(r['y']), r.get('best_match') or r.get('best match') or '?'))
        except Exception: pass
    return out


def vest(J, h):
    """V from the S/N of the injected V 20.5 sources at the same speed, the same way for every peak. The V of the pictures is 0.54 mag fainter
    in the median (148 peaks); it is used, shifted by that, only where a list has no injections."""
    b = (J.get('depth') or {}).get('by_rate') or []; v = np.hypot(h['vx'], h['vy'])
    if not b: return (float(h['vet']['V']) - .54, 'pic') if h.get('vet', {}).get('V') else (None, '')
    return float(20.5 - 2.5 * np.log10(h.get('z0loc', h['z']) / np.interp(v, [(q[0] + q[1]) / 2 for q in b], [q[2] for q in b]))), 'est'


def load():
    F = lite.collect(); K = known_files(); L = {}; P = []
    for i, (key, o) in enumerate(sorted(F.items())):
        J = o['json']; f = lite.Lite(J, key[1]); f.noisy = bool(J.get('noisy')); f.key = key; f.sha = o['sha']; f.src = o['src']; f.cen = link.frame_at(*f.w.all_pix2world([[1023.5, 1023.5]], 0)[0]); L[key] = f; f.pk = {'fwd': [], 'rev': []}
        for d in ('fwd', 'rev'):
            for h in J['peaks'][d]:
                if not (h['good'] and h['z'] >= ZMIN): continue
                n = [q['name'] for q in h.get('known', []) if q['sep'] < 3 and q.get('V', 0) < 23.5] if d == 'fwd' else []; n += [q[2] for q in K.get(key, []) if np.hypot(q[0] - h['x'], q[1] - h['y']) < 2] if d == 'fwd' else []
                t = f.track(h); t.update(h=h, delta=h['delta'], key=key, dir=d, known=n[0] if n else None, V=vest(J, h)[0], n=len(P)); P.append(t); f.pk[d].append(t)
    return L, P


def many(f, h, dx, dy):
    """Lines of the same path moved to many places: arrays for desk.obs. Nine times are enough."""
    T = f.tile(h); n = len(dx); k = np.linspace(0, len(f.t) - 1, 9).astype(int); q = (T.path(h['delta'], h['va'], h['vb'])[k] + [h['x'], h['y']])[None] + np.stack([dx, dy], -1)[:, None]; s = f.w.all_pix2world(q.reshape(-1, 2), 0); u = link.unit(s[:, 0], s[:, 1]).reshape(n, 9, 3); L0 = f.pk0
    y = np.stack([u @ f.cen[0], u @ f.cen[1]], -1) / (u @ f.cen[2])[..., None]; t = np.linspace(-1, 1, 9); r = (y * t[None, :, None]).sum(1) / (t @ t) / ((L0[1] - L0[0]) / 2); return np.concatenate([y.mean(1), r], -1), s.reshape(n, 9, 2)


def moved(f, tb, dx, dy): h = tb['h']; return f.track(dict(h, x=h['x'] + dx, y=h['y'] + dy))


def setup(L, P):
    global LL, PP_, SECT
    LL, PP_ = L, P; SECT = {}
    for f in L.values():
        a = f.pk['fwd'] + f.pk['rev']
        if a: f.pk0 = (a[0]['line']['start'], a[0]['line']['stop']); SECT[f.meta['sector']] = f.pk0


NS = 4       # shifts per new pair of lists; pairs computed before 16:24 UTC had 10, of which publish.py uses 40%


def pair_fits(S, f, at, cand, Y, sig, WW):
    """Screen rows Y (one sigma pair for all) and fit the ones that pass. cand(i) gives the full track of row i."""
    if sig not in WW: WW[sig] = desk.precision(at, sig)
    c = desk.chi(at, WW[sig], Y); out = []
    for i in np.where(c.min(1) < desk.LIM)[0]:
        t = cand(i); q = desk.quick(S, t, at[0][np.argsort(c[i])])
        if link.verdict(q) == 'LINK': out.append((i, q, *grade(S.tr, t, q)))
    return out


GRADE = 'v2'; CUT = 16.81, 15.09; QMIN = 2.


def s_d(t): return (.13 if t['z'] < 7.5 else .09) if t['key'][1] == 'fast' else (.18 if t['z'] < 7.5 else .17)
def s_v(t): return .15 if t['key'][1] == 'fast' else .21


def grade(ta, tb, q):
    """(passes, T, parts) of PROTOCOL-P version 2."""
    if link.verdict(q) != 'LINK' or q['q'] < QMIN: return False, None, None
    d = [np.log(a / t['delta']) / s_d(t) for a, t in zip(dists(ta, tb, q), (ta, tb))]; T = q['chi2'] + d[0]**2 + d[1]**2
    if T > CUT[0]: return False, T, d
    v = dmag(ta, tb, q)
    if v is None: return T <= CUT[1], T, d
    T += v * v / (s_v(ta)**2 + s_v(tb)**2 + .15**2); return T <= CUT[0], T, d


def dists(ta, tb, q):
    """Distance from TESS at both mid times on the joint orbit."""
    a, b = (ta, tb) if ta['line']['start'] < tb['line']['start'] else (tb, ta); D = link.Data([a, b]); p = np.array(q['par']); rho = 1 / p[4]; u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; x = D.o0 + rho * u; w = rho * (p[2] * D.F[0] + p[3] * D.F[1]) + rho * p[5] * u; o = []
    for t in (ta, tb):
        tm = (t['line']['start'] + t['line']['stop']) / 2; X = link.propagate(x, w, D.t0, np.array([tm - rho / link.C]), link.PT[0], link.PP, link.MASS)[0, :3]; o.append(float(np.linalg.norm(X - lite.ephem.tess([tm])[0])))
    return o


def near(S, ta, at):
    """Grid points whose distance A's own curve allows (4.1 widths, the most that T lets through, and one grid step)."""
    k = abs(np.log(1 / S.par[at[0], 4] / ta['delta'])) < 4.1 * s_d(ta) + .1; return tuple(q[k] for q in at)


def dmag(ta, tb, q):
    """V of B minus what A's V predicts at B's time (distance and phase), for the fitted orbit."""
    if ta['V'] is None or tb['V'] is None: return None
    D = link.Data([ta, tb]); p = np.array(q['par']); v = []
    for t in (ta, tb):
        tm = (t['line']['start'] + t['line']['stop']) / 2; k = int(round(tm - link.PT[0])); o = lite.ephem.tess([tm])[0]; sun = link.PP[k, 0]; rho = 1 / p[4]; u = p[0] * D.F[0] + p[1] * D.F[1] + D.F[2]; x = D.o0 + rho * u; w = rho * (p[2] * D.F[0] + p[3] * D.F[1]) + rho * p[5] * u
        X = link.propagate(x, w, D.t0, np.array([tm - rho / link.C]), link.PT[0], link.PP, link.MASS)[0, :3]; v.append(float(known.vmag(0., .15, 0, np.linalg.norm(X - sun), np.linalg.norm(X - o), np.linalg.norm(o - sun))))
    return round((tb['V'] - v[1]) - (ta['V'] - v[0]), 2)


def chance1(S, f, rng, n=12000, maxfit=150, want=10**9):
    """c1 of PROTOCOL-P version 2: (expected links of A with the unmatched peaks of this list, links counted, places fitted)."""
    B = [t for t in f.pk[S.tr['dir']] if not t['known']] if S.reach(f.meta['sector'], f.cen[2]) < 14 else []; at = near(S, S.tr, S.at(f.meta['sector'], f.cen)) if B else ((),); hits = []; tot = 0
    if not len(at[0]): return 0., 0, 0
    per = max(1, n // len(B))
    for tb in B:
        h = tb['h']; x, y = rng.uniform(0, 2048, (2, per)); Y, _ = many(f, h, x - h['x'], y - h['y']); W = desk.precision(at, (tb['line']['sigma_pos'], tb['line']['sigma_rate'])); c = desk.chi(at, W, Y); hits += [(tb, x[i] - h['x'], y[i] - h['y'], at[0][np.argsort(c[i])[:60]]) for i in np.where(c.min(1) < desk.LIM)[0]]
    nl = nf = 0
    for i in rng.permutation(len(hits))[:maxfit]:
        t = dict(hits[i][0], line=moved(f, *hits[i][:3])['line']); nf += 1; nl += grade(S.tr, t, desk.quick(S, t, hits[i][3]))[0]
        if nl >= want: break
    return nl / max(nf, 1) * len(hits) / per, nl, nf


def job(a):
    i, todo = a; ta = PP_[i]; todo = [LL[k] for k in todo]; rng = np.random.default_rng([i, len(todo)] + [int(f.sha[:7], 16) for f in todo]); sec = {f.meta['sector']: SECT[f.meta['sector']] for f in todo}; out = []; tried = []
    if not sec: return out, tried
    S = desk.Src(ta, sec, 4.1 * s_d(ta) + .4)
    for f in todo:
        tried.append(f.key)                                  # tried, also when no orbit can reach this CCD: the forward and reversed pair counts then agree
        if ta['z'] < ZONE and not any(q['z'] >= ZONE for q in f.pk[ta['dir']]): continue
        if S.reach(f.meta['sector'], f.cen[2]) > 14: continue
        at = near(S, ta, S.at(f.meta['sector'], f.cen))
        if not len(at[0]) or np.abs(at[1][:, :2]).max(1).min() > np.radians(12): continue
        WW = {}
        for tb in f.pk[ta['dir']]:
            if max(ta['z'], tb['z']) < ZONE: continue
            h = tb['h']; x, y = rng.uniform(0, 2048, (2, 3 * NS)); ok = np.hypot(x - h['x'], y - h['y']) > 100; dx, dy = np.r_[0, x[ok][:NS] - h['x']], np.r_[0, y[ok][:NS] - h['y']]; Y, _ = many(f, h, dx, dy)
            for j, q, good, T, d in pair_fits(S, f, at, lambda j: dict(tb, line=moved(f, tb, dx[j], dy[j])['line']) if j else tb, Y, (tb['line']['sigma_pos'], tb['line']['sigma_rate']), WW):
                kind = {('fwd', 0): 'real', ('fwd', 1): 'shift', ('rev', 0): 'rev', ('rev', 1): 'revshift'}[ta['dir'], int(j > 0)]
                if j and not good: continue
                out.append(dict(ns=NS, kind=kind, good=bool(good), T=T, dist=d, A=ta['id'], B=tb['id'], na=ta['n'], nb=tb['n'], za=ta['z'], zb=tb['z'], c1=None, dV=dmag(ta, tb, q), **{k: q[k] for k in ('chi2', 'dof', 'prob', 'r', 'sigma_r', 'a', 'e', 'i', 'q')}, par=q['par'], t0=q['t0']))
    return out, tried


def run(procs=4, shifts=10, log=print):
    """Only list pairs that are not in the cache (by content of both files) are computed. Names of known objects are put on afterwards."""
    t0 = time.time(); L, P = load(); setup(L, P); cf = lite.C / f'pairs_{GRADE}_{shifts}.pkl'; C = pickle.load(open(cf, 'rb')) if cf.exists() else {}; jobs = []
    for A in L.values():
        t = A.pk['fwd'] + A.pk['rev']; todo = [B.key for B in L.values() if t and hasattr(B, 'pk0') and B.pk0[0] > A.pk0[1] and (A.sha, B.sha) not in C]
        if todo: jobs += [(q['n'], todo) for q in t]
    log(f'{len(L)} lists, {len(P)} peaks, {len(jobs)} tracks with new pairs, {time.time()-t0:.0f} s', flush=True); jobs = [jobs[k] for k in np.random.default_rng(0).permutation(len(jobs))]; new = {}
    loc = {}; 
    for f in L.values():
        for k, q in enumerate(f.pk['fwd'] + f.pk['rev']): loc[q['n']] = (f.sha, k)
    for i, td in jobs:
        for k in td: new.setdefault((loc[i][0], L[k].sha), [[], []])
    lite.SNAP.write_text(json.dumps({'|'.join(k): dict(sha=f.sha, src=f.src, part='', also=[]) for k, f in L.items()}))
    if jobs:
        pass
        with Pool(procs) as p:      # forked: the workers share the loaded lists
            for k, ((i, td), (o, t)) in enumerate(zip(jobs, p.imap(job, jobs, chunksize=4))):
                for r in o: r.update(la=loc[r['na']], lb=loc[r['nb']]); new[r['la'][0], r['lb'][0]][0].append(r)
                for q in t: new[loc[i][0], L[q].sha][1].append(loc[i][1])
                if k % 400 == 399: log(f'{k+1}/{len(jobs)} tracks, {time.time()-t0:.0f} s', flush=True)
        C.update(new); pickle.dump(C, open(cf.with_suffix('.tmp'), 'wb')); cf.with_suffix('.tmp').rename(cf)
    num = {v: k for k, v in loc.items()}; R = []; tr = {}; sh = {f.sha: f for f in L.values()}
    for (a, b), (o, t) in C.items():
        if a not in sh or b not in sh: continue
        for r in o: r = dict(r, na=num[r['la']], nb=num[r['lb']]); r.update(ka=P[r['na']]['known'], kb=P[r['nb']]['known'], noisy=sh[a].noisy or sh[b].noisy); R.append(r)
        for q in t: tr.setdefault(num[a, q], []).append(sh[b].key)
    log(f'done {time.time()-t0:.0f} s', flush=True); return L, P, R, tr


if __name__ == '__main__':
    pr, sh = int(sys.argv[2]) if len(sys.argv) > 2 else 4, int(sys.argv[3]) if len(sys.argv) > 3 else 10; L, P, R, tr = run(pr, sh)
    info = lambda t: dict(id=t['id'], key=list(t['key']), sector=t['sector'], dir=t['dir'], x=t['h']['x'], y=t['h']['y'], z=t['h']['z'], vx=t['h']['vx'], vy=t['h']['vy'], v=float(np.hypot(t['h']['vx'], t['h']['vy'])), V=t['V'], delta=t['delta'], known=t['known'], src=L[t['key']].src, line=t['line'], noisy=L[t['key']].noisy)
    json.dump(dict(time=time.strftime('%H:%M', time.gmtime()), shifts=sh, lists=[[*k, L[k].src, L[k].noisy] for k in L], peaks=[info(t) for t in P], links=R, tried={str(k): [list(q) for q in v] for k, v in tr.items()}), open(sys.argv[1], 'w'), default=float)
    print('links', {k: sum(r['kind'] == k for r in R) for k in ('real', 'rev', 'shift', 'revshift')})
