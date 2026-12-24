"""Slow range with grid floor 5.0, one field or one strip, with planted objects of the expected brightness.

  python -m refloor.run load NAME            # loads what refloor/jobs.json says for NAME
  python -m refloor.run search NAME          # clean, blind search forward and reversed, then plants, then the result file

One search at floor 5.0 gives both lists: a list at floor 6.0 is made of the same hits whose grid value z0 is 6.0 or more
(refinement of one grid peak does not depend on the others). Cuts, removal of duplicates and local scaling run for each list on its own.
"""
import json, sys, time, shutil, numpy as np
from pathlib import Path
from search import stack, clean, report, geom, inject, prf, load, cuts
from methods import strip
ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / 'results' / 'part-refloor'; J = json.load(open(ROOT / 'refloor' / 'jobs.json')); MODE = 'slow'
PLANTS = 64          # per row of eight tiles


def where(n): return ROOT / 'data' / ('rf_' + n)


def do_load(n):
    j = J[n]; d = where(n)
    if (d / 'meta.json').exists(): return
    if j.get('rows'): strip.main(*j['field'], *j['rows'], str(d))
    else: q = load.main(*j['field']); Path(q).rename(d)


def tiles(d, n):
    m = json.load(open(d / 'meta.json')); a, b = m.get('blocks', [0, 2048]); return [(x, y) for y in range(-(-a // 256) * 256, b // 256 * 256, 256) for x in range(0, 2048, 256)]


def do_clean(d, tag='', src='cube.npy', rng=None):
    m = json.load(open(d / 'meta.json')); m.setdefault('blocks', [0, 2048]); bins = clean.groups(m, clean.CFG[MODE]['hours']); T = len(bins); b = m['bins']
    from concurrent.futures import ProcessPoolExecutor
    for q in 'ND': np.lib.format.open_memmap(d / f'{q}_{MODE}{tag}.npy', mode='w+', dtype='i1', shape=(T, 2048, 2048))
    np.lib.format.open_memmap(d / f'norm_{MODE}{tag}.npy', mode='w+', dtype='f4', shape=(16, 16)); prf.raw(m['sector'], m['cam'], m['ccd']); clean.asteroids(m)
    json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in bins], open(d / f't_{MODE}.json', 'w'))
    with ProcessPoolExecutor(4) as p: list(p.map(clean.work, [(str(d), y, MODE, tag, bins, src) for y in range(*(rng or m['blocks']), 128)]))


def lists(F, P, sign, floor, known=True):
    P = {k: dict(v, hits=[h for h in v['hits'] if h['z0'] >= floor]) for k, v in P.items()}; H = report.localise(F, report.dedupe(F, P, sign, 6.0), sign); m = F.meta
    if known and sign > 0:
        from search.known import match
        for h in H: h['known'] = [dict(name=q['name'], V=q['V'], sep=round(float(q.get('sep_px', -1)), 1)) for q in match(m['sector'], m['cam'], m['ccd'], F.tref, h['x'], h['y'], h['vx'], h['vy'])][:2]
    return H


def plant(d, spec, rows, seed=11):
    """Adds objects with the distance, velocity (within 0.6 px/day) and brightness of the prediction to the cube, before star subtraction."""
    meta = json.load(open(d / 'meta.json')); w = load.get_wcs(meta); b = meta['bins']; t = np.array([q['btjd'] for q in b]); tref = (t[0] + t[-1]) / 2; obs = geom.observer(t); sub = (np.arange(3) - 1) / 3 * meta['hours'] / 24; ts = (t[:, None] + sub).ravel(); Rs = obs(ts); r = np.random.default_rng(seed)
    C = np.lib.format.open_memmap(d / 'cube.npy', mode='r+'); add = {}; out = []; n = PLANTS * len(rows); tries = 0
    while len(out) < n and tries < 40 * n:
        tries += 1; s = spec[len(out) % len(spec)]; y0 = rows[len(out) % len(rows)]; x, y = r.uniform(8, 2039), r.uniform(max(8, y0 + 2), min(2039, y0 + 254)); T = geom.Tile(w, x, y, t, obs, tref); dl = s['delta'] * np.exp(r.normal(0, .08)); e = 1e-3
        rh = np.linalg.norm(T.R0 + dl * T.n); vm = np.sqrt(2 * geom.GM / rh); v = lambda a, c: geom.linear(ts, T.path(dl, a, c, ts, R=Rs), tref); v0 = v(0., 0.); A = np.c_[v(e, 0.) - v0, v(0., e) - v0] / e
        goal = np.array(s['v']) + r.uniform(-.6, .6, 2); va, vb = np.linalg.solve(A, goal - v0)
        if va * va + vb * vb > .95 * vm**2 or not geom.REPORT[MODE][0] - .1 < np.hypot(*goal) < 6.3: continue
        vrad = r.normal(0, .15 * vm); P = T.path(dl, va, vb, ts, vr=vrad, R=Rs) + [x, y]; sp = geom.linear(ts, P, tref); V = s['V']; fl = 10 ** (-.4 * (V - inject.VT - inject.ZP)); K0 = prf.model(meta['sector'], meta['cam'], meta['ccd'], x, y); X = P.reshape(len(t), 3, 2); c = np.rint(X[:, 1]).astype(int); K = np.zeros((len(t), 11, 11)); on = 0
        for k in range(3): K += prf.stamp(K0, X[:, k, 0] - c[:, 0], X[:, k, 1] - c[:, 1]) / 3
        for i in range(len(t)):
            if 5 <= c[i, 0] < 2043 and 5 <= c[i, 1] < 2043: add.setdefault(b[i]['bin'], []).append((*c[i], (fl * K[i]).astype('f4'))); on += 1
        out.append(dict(x=x, y=y, vx=float(sp[0]), vy=float(sp[1]), rate=float(np.hypot(*sp)), delta=float(dl), V=V, frac=on / len(t), who=s['who'], va=float(va), vb=float(vb), vr=float(vrad)))
    for i, L in add.items():
        z = np.array(C[i], 'f4')
        for cx, cy, k in L: z[cy - 5:cy + 6, cx - 5:cx + 6] += k
        C[i] = z
    C.flush(); return out


def orbit_path(F, who):
    """Pixel path of an object with a ground orbit at the bin times (barycentric state, planets, TESS place, light time)."""
    sys.path[:0] = [str(ROOT / 'tools' / 'c')]; import link, ephem; from search import known
    G = {**json.load(open(ROOT / 'refloor/ground_orbits.json')), **json.load(open(ROOT / 'refloor/ground_orbits2.json'))}[who]; jd = G['epoch']; x, v = np.array(G['state'][:3]), np.array(G['state'][3:]); t0 = float(np.round(jd - link.PT[0]) + link.PT[0]); i = int(round(t0 - link.PT[0])); q = t0 - jd; a = sum(link.GM * m * (link.PP[i, k] - x) / np.linalg.norm(link.PP[i, k] - x)**3 for k, m in enumerate(link.MASS)); x = x + v * q + a * q * q / 2; v = v + a * q
    tn = np.linspace(F.t[0], F.t[-1], 9) + 2457000; o = []
    for t in tn:
        ob = ephem.tess([t])[0]; lt = 0          # cube times are barycentric; the difference to spacecraft time (up to 8 min) is under 0.03 px here
        for _ in range(3): D = link.propagate(x, v, t0, np.array([t - lt]), link.PT[0], link.PP, link.MASS)[0, :3] - ob; lt = np.linalg.norm(D) / link.C
        o.append(np.array(known.sky2pix(F.w, *known.unit2sky((D / np.linalg.norm(D))[:, None])))[:, 0])
    from scipy.interpolate import CubicSpline
    return CubicSpline(tn - 2457000, np.array(o))(F.t)


def inside(h, q):
    m = q.get('margin', 15); sp = np.hypot(h['vx'], h['vy']); return q['x'][0] - m < h['x'] < q['x'][1] + m and q['y'][0] - m < h['y'] < q['y'][1] + m and q['speed'][0] - .5 < sp < q['speed'][1] + .5


def main(n):
    j = J[n]; d = where(n); t0 = time.time(); OUT.mkdir(parents=True, exist_ok=True); f = OUT / f'{n}_slow_floor5.json'
    if f.exists(): print('done', n); return
    if j.get('kind') == 'none': return
    if j.get('kind') == 'light':
        from refloor import known_light
        known_light.main(d, ROOT / 'refloor' / f'light_{n}.json'); shutil.rmtree(d); return
    G = tiles(d, n)
    if not (d / f't_{MODE}.json').exists(): do_clean(d)
    P = stack.run(d, MODE, only=G); F = stack.Field(d, MODE); m = F.meta; res = dict(name=n, sector=m['sector'], cam=m['cam'], ccd=m['ccd'], mode=MODE, rows=m.get('blocks', [0, 2048]), tiles=len(G), frames=m['frames'], bins=len(F.t), tref=F.tref, threshold=cuts.THR, floor=stack.FLOORS[MODE], cap=stack.CAP, boxes=j['boxes'], lists={})
    for fl in (6.0, 5.0):
        L = {nm: lists(F, P[s], s, fl) for s, nm in ((1, 'fwd'), (-1, 'rev'))}
        res['lists'][str(fl)] = dict(count={k: {str(t): int(sum(h['good'] and h['z'] >= t for h in H)) for t in (6.5, 7, 7.5, 8)} for k, H in L.items()}, peaks={k: [h for h in H if h['z'] >= 6.5] for k, H in L.items()})
        for b in j['boxes']: b.setdefault('found', {})[str(fl)] = [dict((k, round(h[k], 2)) for k in ('x', 'y', 'vx', 'vy', 'delta', 'z', 'z0')) | dict(good=h['good'], known=[q['name'] for q in h['known']]) for h in L['fwd'] if h['z'] >= 6.0 and inside(h, b)]
    try:
        from search import vet
        for b in j['boxes']:
            for i, h in enumerate([h for h in L['fwd'] if h['good'] and h['z'] >= 6.0 and inside(h, b)][:4]): b.setdefault('pictures', []).append(dict(x=h['x'], y=h['y'], **vet.picture(F, h, OUT / f"{n}_{b['who'].replace(' ', '')}_{i+1}.png", 1, f"{n} {b['who']}")))
    except Exception as e: print('picture failed', repr(e), flush=True)
    json.dump(res, open(f, 'w'), default=float); print(n, 'real', round(time.time() - t0), 's', {k: v['count'] for k, v in res['lists'].items()}, flush=True)
    for b in j['boxes']: print('  BOX', b['who'], b['found'], flush=True)
    try:
        from refloor import fixed
        a = time.time(); L5 = res['lists']['5.0']['peaks']; X = []; lab = []
        for s, nm in ((1, 'fwd'), (-1, 'rev')):
            for h in sorted([h for h in L5[nm] if h['good']], key=lambda h: -h['z'])[:20 if len(G) < 64 else 0]: X.append(s * F.tile_of(h).path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]); lab.append(dict(dir=nm, x=round(h['x'], 1), y=round(h['y'], 1), z=round(h['z'], 2), z0loc=round(h.get('z0loc', h['z']), 2), known=[q['name'] for q in h.get('known', [])]))
        for b in j['boxes']:
            if b['source'] == 'ground orbit': X.append(orbit_path(F, b['who'])); lab.append(dict(dir='place', who=b['who'], x=b['x'][0], y=b['y'][0]))
        if X:
            k = [i for i, q in enumerate(lab) if q['dir'] == 'place']; m_ = [i for i in range(len(lab)) if i not in k]; res['rescored'] = [dict(lab[i], **(o or {})) for I_, nc in ((k, 300), (m_, 24)) if I_ for i, o in zip(I_, fixed.rescore(d, F, np.array([X[i] for i in I_]), nctl=nc))]
        if X: [print('  PLACE', q, flush=True) for q in res['rescored'] if q['dir'] == 'place']; print('  rescored', len(X), 'tracks', round(time.time() - a), 's', flush=True)
        json.dump(res, open(f, 'w'), default=float)
    except Exception as e: import traceback; traceback.print_exc(); print('  rescore failed', repr(e), flush=True)
    sp = [dict(who=b['who'], V=b['V'], v=b['v'], delta=b['delta']) for b in j['boxes'] if b.get('V')]
    if sp:
        rows = sorted({y for x, y in G}) if m.get('blocks') else sorted({int(np.clip(np.mean(b['y']), 0, 2047)) // 256 * 256 for b in j['boxes'] if b.get('V')}); I = plant(d, sp, rows); lim = m.get('blocks', [0, 2048]); do_clean(d, '_p', rng=(max(lim[0], min(rows) - 128), min(lim[1], max(rows) + 384))); Q = stack.run(d, MODE, signs=(1,), only=[g for g in G if g[1] in rows], tag='_p'); FP = stack.Field(d, MODE, '_p'); res['plants'] = []
        Z = {fl: inject.match(I, {'a': dict(hits=[h for h in lists(FP, Q[1], 1, fl, False) if h['good']])}, MODE, 0.) for fl in (6.0, 5.0)}; w = np.array([o['who'] for o in I]); fr = np.array([o['frac'] for o in I])
        for s in sp:
            k = (w == s['who']) & (fr > .6); res['plants'].append(dict(who=s['who'], V=round(s['V'], 2), n=int(k.sum()), **{f'found_{t}_floor{fl:g}': int((Z[fl][k] >= t).sum()) for fl in (6.0, 5.0) for t in (6.5, 7.5)}, z_quartiles=[round(float(q), 1) for q in np.percentile(Z[5.0][k], [25, 50, 75])])); print('  PLANTS', res['plants'][-1], flush=True)
        try:
            from refloor import fixed
            K = [i for i, o in enumerate(I) if o['frac'] > .6][::3]; m2 = FP.meta; tr = (m2['bins'][0]['btjd'] + m2['bins'][-1]['btjd']) / 2; Y = []
            for i in K:
                o = I[i]; T = geom.Tile(FP.w, o['x'], o['y'], FP.t, FP.obs, tr); Y.append(T.path(o['delta'], o['va'], o['vb'], vr=o['vr']) + [o['x'], o['y']])
            fx = fixed.rescore(d, FP, np.array(Y), nctl=16)
            for i, o in zip(K, fx): I[i].update(flux=o['flux'] if o else float('nan'), base=o['base'] if o else float('nan'), fixed=o['fixed'] if o else float('nan'))
            for s in sp:
                q = np.array([[I[i]['base'], I[i]['fixed']] for i in K if I[i]['who'] == s['who']]).reshape(-1, 2); g = 2.5 * np.log10(np.median(q[:, 1]) / np.median(q[:, 0])); r_ = dict(who=s['who'], n=len(q), base_quartiles=np.nanpercentile(q[:, 0], [25, 50, 75]).round(1).tolist(), fixed_quartiles=np.nanpercentile(q[:, 1], [25, 50, 75]).round(1).tolist(), gain_mag=round(float(g), 2), flux_ratio_quartiles=np.nanpercentile([I[i]['flux'] / 10 ** (-.4 * (I[i]['V'] - inject.VT - inject.ZP)) for i in K if I[i]['who'] == s['who']], [25, 50, 75]).round(2).tolist()); res.setdefault('plants_forced', []).append(r_); print('  PLANTS FORCED', r_, flush=True)
        except Exception as e: import traceback; traceback.print_exc()
        res['plant_list'] = [dict((a, round(o[a], 2) if a != 'who' else o[a]) for a in o) | dict(z6=round(float(a6), 2), z5=round(float(a5), 2)) for o, a6, a5 in zip(I, Z[6.0], Z[5.0])]
    res['seconds'] = round(time.time() - t0); json.dump(res, open(f, 'w'), default=float); print('FINISHED', n, res['seconds'], 's', time.strftime('%H:%M:%S', time.gmtime()), flush=True)
    if 'keep' not in sys.argv: shutil.rmtree(d)


if __name__ == '__main__': (do_load if sys.argv[1] == 'load' else main)(sys.argv[2])
