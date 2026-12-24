#!/usr/bin/env python3
"""Session F: ZTF over all seasons for one peak.   fz.py START.json OUTDIR
Worker B's arc.py (tools/b) with two changes: (1) planets, through the difference n-body minus two-body of the current best orbit
(nb.py), added to every path; (2) the shells and the test of results/followup/s0017_1_3_955_1606_rules_F.txt.
Every shell is tested on its own images with the orbits fitted to earlier shells, before it enters a fit."""
import json, math, os, pickle, sys, time, numpy as np, concurrent.futures as cf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '../../../tools/b'))
import archives as A, ztf_stack as Z, arc, nb
from astropy.time import Time
GM, C, AS = A.GM, A.C, arc.AS
SHELLS = [(0, 13), (13, 25), (25, 45), (45, 75), (75, 130), (130, 500), (500, 870), (870, 1240), (1240, 1600), (1600, 1970), (1970, 2340)]
FIRST_ZTF = 58178.          # March 2018


def irsa_list(el, start, stop, step=3.):
    """As archives.ztf_irsa, with more patience (4 at a time, 7 tries, waits up to 40 s) and a stop if over 20% of the time blocks stay unanswered."""
    import csv, io
    t = np.arange(start + step / 2, stop, step)
    if not len(t): return []
    ra, dec, _ = A.ephem(el, t, 'ztf'); miss = []
    def one(i):
        for k in range(7):
            try:
                x = A.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', dict(POS=f'{ra[i]:.5f},{dec[i]:.5f}', ct='csv', WHERE=f'obsjd>{t[i] - step / 2 + 2400000.5:.4f} AND obsjd<{t[i] + step / 2 + 2400000.5:.4f}'), timeout=40, tries=1).text
                if x.lstrip().startswith('<'): raise IOError('html answer')
                return list(csv.DictReader(io.StringIO(x)))
            except Exception: time.sleep(min(40, 3 * 2 ** k))
        miss.append(float(t[i])); return []
    out = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for l in ex.map(one, range(len(t))):
            for q in l:
                if int(q['infobits']) >= 33554432: continue
                n = f"ztf_{q['filefracday']}_{int(q['field']):06d}_{q['filtercode']}_c{int(q['ccdid']):02d}_{q['imgtypecode']}_q{q['qid']}_sciimg"
                out[n] = dict(archive='ztf', image=n, mjd=float(q['obsjd']) - 2400000.5 + float(q['exptime']) / 172800, filt=q['filtercode'], exptime=float(q['exptime']), maglim=float(q['maglimit']))
    if miss: print(f'  IRSA gave no answer for {len(miss)} of {len(t)} time blocks', flush=True)
    if len(miss) > .2 * len(t): raise IOError(f'IRSA unanswered for {len(miss)} of {len(t)} blocks: stop, run again later')
    r = sorted(out.values(), key=lambda q: q['mjd'])
    if r:
        for q, a, d in zip(r, *A.ephem(el, [q['mjd'] for q in r], 'ztf')[:2]): q.update(ra=float(a), dec=float(d))
    return r


class Path(arc.Path):
    grid = None
    def set_ref(s, p, lo, hi):
        """p (6,): reference orbit. Tabulates n-body minus two-body, heliocentric, daily."""
        X, V, D = s.state(p[None]); X, V, D = X[0], V[0], D[0]; te = s.t0 - D / C; tdb = Time(te, format='mjd', scale='utc').tdb.mjd; off = tdb - te
        g = np.arange(math.floor(lo) - 2., math.ceil(hi) + 3.); sp, sv = nb.bodyv(10, tdb); f = nb.integrate(X + sp, V + sv, tdb, g + off)
        s.grid = g; s.dl = f(g + off) - nb.body(10, g + off) - arc.kepler(X[None], V[None], (g - te)[None])[0]; s.lt_ref = D / C
    def sky(s, p, mjd, ob):
        X, V, D = s.state(p); lt = np.tile(D[:, None] / C, (1, len(mjd)))
        if s.grid is not None: d = np.stack([np.interp(mjd - s.lt_ref, s.grid, s.dl[:, k]) for k in range(3)], 1)[None]
        else: d = 0.
        for _ in range(3): Y = arc.kepler(X, V, mjd[None] - s.t0 + D[:, None] / C - lt) + d - ob[None]; L = np.linalg.norm(Y, axis=2); lt = L / C
        return Y / L[..., None]


class Images(arc.Images):
    def __init__(s, rows, P, cloud):
        t = np.array([r['mjd'] for r in rows]); ob = arc.observer(t); U = P.sky(cloud[:400], t, ob); m = np.median(U, 0); m /= np.linalg.norm(m, axis=1)[:, None]
        ra, de = np.arctan2(m[:, 1], m[:, 0]), np.arcsin(m[:, 2]); e = np.stack([-np.sin(ra), np.cos(ra), 0 * ra], 1); q = np.cross(m, e)
        sp = np.percentile(np.abs(np.stack([(U * e).sum(2), (U * q).sum(2)])).max(0), 98, axis=0) / AS if len(t) else np.zeros(0)      # amendment 1: 98% of the cloud, not its most distant orbit
        s.spread = float(np.median(sp)) if len(sp) else 0.; s.R1 = max(15., 1.5 * s.spread); s.R2 = max(60., 4 * s.spread); extra = s.R2 + 12
        H = int(min(sp.max(), 300) + extra) if len(sp) else 1; s.H = H
        if H > 700: raise MemoryError(f'predicted region too wide: half-width {s.spread:.0f} arcsec')
        psi = np.zeros((len(rows), 2 * H + 1, 2 * H + 1), 'f4'); phi = np.zeros_like(psi)
        def one(i):
            h = int(min(sp[i], 300) + extra)
            try: v = Z.load(rows[i], math.degrees(ra[i]) % 360, math.degrees(de[i]), h)
            except Exception as x: return False
            a, b = v; s1 = a / np.sqrt(np.maximum(b, 1e-12)); g = b > 0
            if g.mean() < .2: return False
            nn = max(1.4826 * np.median(abs(s1[g])), 1); bad = abs(s1 / nn) > 6; a[bad] = 0; b[bad] = 0; psi[i, H - h:H + h + 1, H - h:H + h + 1] = a / nn ** 2; phi[i, H - h:H + h + 1, H - h:H + h + 1] = b / nn ** 2; return True
        with cf.ThreadPoolExecutor(6) as ex: z = list(ex.map(one, range(len(rows))))
        k = [i for i in range(len(rows)) if z[i]]; s.psi, s.phi = (psi[k], phi[k]) if len(k) < len(rows) else (psi, phi)
        s.t, s.ob, s.m, s.e, s.q = t[k], ob[k], m[k], e[k], q[k]; s.rows = [rows[i] for i in k]; s.lost = len(rows) - len(k)


def zsum(ims, P, q, dx=0., dy=0.):
    a = b = 0.
    for i in ims:
        if len(i.t): u, v = i.sums(P, q, dx, dy); a = a + u.sum(1); b = b + v.sum(1)
    if np.isscalar(b): return np.zeros(len(q)), np.zeros(len(q)), np.zeros(len(q))
    return np.where(b > 0, a / np.sqrt(np.maximum(b, 1e-9)), 0), a, b


def test(ims, P, q, flux, rng, n=300):
    """ims: Images of the new shell. q: orbits from the earlier fit. flux: fitted flux (a/b units)."""
    ims = [i for i in ims if len(i.t)]
    if not ims: return dict(images=0, verdict='no images')
    R1 = max(i.R1 for i in ims); R2 = max(i.R2 for i in ims); z, a, b = zsum(ims, P, q); j = int(z.argmax()); ph = rng.uniform(0, 2 * np.pi, n); rr = rng.uniform(R1, R2, n)
    null = np.array([zsum(ims, P, q, u * math.cos(v), u * math.sin(v))[0].max() for u, v in zip(rr, ph)]); p = (1 + int((null >= z.max()).sum())) / (n + 1); exp = float(flux * math.sqrt(max(np.median(b), 0)))
    ok = bool(z.max() >= 5 and p < .01); fair = exp >= 6; lim5 = float(Z.ZP0 - 2.5 * math.log10(5 / math.sqrt(max(np.median(b), 1e-9))))
    return dict(images=int(sum(len(i.t) for i in ims)), sn_best=float(z.max()), sn_median=float(np.median(z)), null_max=float(null.max()), null_median=float(np.median(null)), p=p, expected_sn=exp, R=[R1, R2],
                halfwidth=float(max(i.spread for i in ims)), lim5=lim5, verdict='PASS' if ok else ('fair miss' if fair else 'too shallow'), rmag_new=float(Z.ZP0 - 2.5 * math.log10(max(a[j] / max(b[j], 1e-9), 1e-9))))


def main():
    o = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); P = Path(o); rng = np.random.default_rng(1); T0 = time.time()
    log = lambda *a: (print(time.strftime('%H:%M:%S', time.gmtime()), f'{time.time() - T0:5.0f}s', *a, flush=True)); n = 60000; maxmjd = float(os.environ.get('MAXMJD', 61400))
    s = np.c_[rng.normal(0, o['epos'], (n, 2)) + o.get('p0', [0, 0]), rng.normal(0, 1, (n, 2)) * o['evel'] + [o['mura'], o['mudec']], np.log(rng.uniform(o['dist'] * .6, o['dist'] * 1.6, n)), rng.normal(0, 3e-3, n) / o['dist']]
    X, V, D = P.state(s); r = np.linalg.norm(X, axis=1); s = s[(V * V).sum(1) < 1.9 * GM / r]; log(len(s), 'starting orbits'); im = []; res = []; ch = None; flux = None
    el = lambda c: A.state_to_elements(*[v[0] for v in P.state(c)[:2]], P.t0 - math.exp(c[0, 4]) / C)
    def rows_for(mid, a, b):
        f = f'{out}/list_{a:.0f}_{b:.0f}.pkl'
        if os.path.exists(f): return pickle.load(open(f, 'rb'))
        lo, hi = max(P.t0 - b, FIRST_ZTF), P.t0 - a; before = irsa_list(el(mid), lo, hi) if hi > lo and a > 0 else []
        after = irsa_list(el(mid), P.t0 + a, min(P.t0 + b, maxmjd)) if a > 0 else irsa_list(el(mid), P.t0 - b, P.t0 + b)
        r_ = (before, after); pickle.dump(r_, open(f, 'wb')); return r_
    def refine(ch, zc):
        """Amendment 2: drop walkers that have not arrived (S/N^2/2 more than 12 below the best), sample again, cut again."""
        for _ in range(2):
            k = zc ** 2 / 2 > zc.max() ** 2 / 2 - 12; ch, zc = ch[k], zc[k]; P.set_ref(ch[int(zc.argmax())], FIRST_ZTF - 40, maxmjd + 40)
            if _ == 0: ch, zc = arc.sample(P, im, ch[rng.choice(len(ch), 6000)], steps=600)
        return ch, zc
    resumed = False
    old = json.load(open(f'{out}/fz.json'))['shells'] if os.path.exists(f'{out}/fz.json') else []
    for a, b in SHELLS:
        f_ = f'{out}/chain_{b:.0f}.pkl'; rec0 = next((r_ for r_ in old if r_['shell'] == [a, b]), None)
        if rec0 is not None and (os.path.exists(f_) or 'best' not in rec0):       # finished in an earlier run: take the result, load its images again
            res.append(rec0)
            if os.path.exists(f_):
                d_ = pickle.load(open(f_, 'rb')); k_ = d_['z'] ** 2 / 2 > d_['z'].max() ** 2 / 2 - 12; d_['chain'], d_['z'] = d_['chain'][k_], d_['z'][k_]; P.set_ref(d_['chain'][int(d_['z'].argmax())], FIRST_ZTF - 40, maxmjd + 40); before, after = rows_for(None, a, b); I = [Images(r_, P, d_['chain'][rng.permutation(len(d_['chain']))]) for r_ in (before, after)]
                keep = [i for i, k in zip(I, ('test_before', 'test_after')) if len(i.t) and (a < 130 or rec0.get(k, rec0.get('test_all', {})).get('verdict') == 'PASS')]; im += keep; ch, zc = d_['chain'], d_['z']
                resumed = True; _, a_, b_ = zsum(im, P, ch[[int(zc.argmax())]]); flux = float(a_[0] / b_[0]); log(f'shell {a} to {b}: taken from the earlier run, {sum(len(i.t) for i in keep)} images loaded again')
            continue
        if resumed and a >= 500:
            resumed = False; ch, zc = refine(ch, zc); e = arc.elements(P, ch); res[-1]['refit_cleaned'] = dict(z_all=float(zc.max()), elements=e, best=ch[int(zc.argmax())].tolist(), kept=len(ch)); log('  cleaned chain of the last finished shell:', len(ch), 'orbits, S/N', round(float(zc.max()), 1), json.dumps(e))
            json.dump(dict(start=o, shells=res), open(f'{out}/fz.json', 'w'), indent=1); pickle.dump(dict(start=o, chain=ch, z=zc, shell=res[-1]['shell'], cleaned=True), open(f'{out}/chain_{res[-1]["shell"][1]:.0f}_cleaned.pkl', 'wb'))
        if ch is None: mid = s[[int(np.argmin(np.abs(s[:, 4] - np.median(s[:, 4])) + 1e3 * np.abs(s[:, 5]) + np.hypot(s[:, 0] - o.get('p0', [0, 0])[0], s[:, 1] - o.get('p0', [0, 0])[1]) * 1e-3))]]; cloud = s      # a bound starting orbit near the middle (only used to list images)
        else: mid = ch[[int(zc.argmax())]]; cloud = ch[rng.permutation(len(ch))]
        P.set_ref(mid[0], FIRST_ZTF - 40, maxmjd + 40)
        before, after = rows_for(mid, a, b); log(f'shell {a} to {b} d: listed {len(before)} before, {len(after)} after')
        I = [Images(r_, P, cloud) for r_ in (before, after)]; rec = dict(shell=[a, b], listed=[len(before), len(after)], usable=[len(i.t) for i in I], halfwidth=[i.spread for i in I]); log('  usable', rec['usable'], 'half-width of predicted places', [round(i.spread, 1) for i in I])
        add = I; SCREEN = os.environ.get('SCREEN') == '1'
        if SCREEN and ch is not None and a < 130 and sum(len(i.t) for i in I) < 15:
            rec['note'] = 'fewer than 15 usable images: skipped'; res.append(rec); log('  ' + rec['note']); json.dump(dict(start=o, shells=res), open(f'{out}/fz.json', 'w'), indent=1); continue
        if ch is not None:
            q = ch[rng.choice(len(ch), 3000)]; rec['test_all'] = test(I, P, q, flux, rng); log('  TEST new images only, all:', json.dumps(rec['test_all']))
            if a >= 130 and len(I[0].t) and len(I[1].t):
                rec['test_before'] = test(I[:1], P, q, flux, rng); rec['test_after'] = test(I[1:], P, q, flux, rng); log('  TEST before:', json.dumps(rec['test_before'])); log('  TEST after:', json.dumps(rec['test_after']))
                add = [i for i, k in zip(I, ('test_before', 'test_after')) if rec[k]['verdict'] == 'PASS']
            elif rec['test_all']['verdict'] != 'PASS' and a >= 130: add = []
            if SCREEN and a < 130 and rec['test_all']['verdict'] != 'PASS':
                rec['note'] = 'screen: shell failed, run stopped'; res.append(rec); log('  ' + rec['note']); json.dump(dict(start=o, shells=res), open(f'{out}/fz.json', 'w'), indent=1); break
        im += [i for i in add if len(i.t)]
        if not add and a >= 130:
            log('  shell not added (test not passed)'); res.append(rec); json.dump(dict(start=o, shells=res), open(f'{out}/fz.json', 'w'), indent=1)
            if a == 130 and all(rec.get(k, {}).get('verdict') == 'fair miss' for k in ('test_before', 'test_after')): log('both seasons fair misses: stop'); break
            continue
        if ch is None:
            z = np.concatenate([zsum(im, P, s[i:i + 2000])[0] for i in range(0, len(s), 2000)]); log('  best starting orbit S/N', round(float(z.max()), 1)); start = s[np.argsort(-z)[:3000]]
        else: start = ch[rng.choice(len(ch), 6000)]
        ch, zc = arc.sample(P, im, start); i = int(zc.argmax())
        P.set_ref(ch[i], FIRST_ZTF - 40, maxmjd + 40); ch, zc = arc.sample(P, im, ch[rng.choice(len(ch), 6000)], steps=600); i = int(zc.argmax())     # again with the planets taken along the fitted orbit
        if a >= 130: ch, zc = refine(ch, zc); i = int(zc.argmax())
        _, a_, b_ = zsum(im, P, ch[[i]]); flux = float(a_[0] / b_[0]); e = arc.elements(P, ch)
        rec['lim5_fit'] = float(Z.ZP0 - 2.5 * math.log10(5 / math.sqrt(max(float(b_[0]), 1e-9))))
        rec.update(z_all=float(zc.max()), z_median=float(np.median(zc)), rmag=float(Z.ZP0 - 2.5 * math.log10(max(flux, 1e-9))), elements=e, best=ch[i].tolist(), images_in_fit=int(sum(len(q_.t) for q_ in im))); res.append(rec)
        log(f'  FIT all {rec["images_in_fit"]} images: S/N {zc.max():.1f}, r {rec["rmag"]:.2f}, orbit', json.dumps(e))
        json.dump(dict(start=o, shells=res), open(f'{out}/fz.json', 'w'), indent=1); pickle.dump(dict(start=o, chain=ch, z=zc, shell=[a, b]), open(f'{out}/chain_{b:.0f}.pkl', 'wb'))
    log('done')
if __name__ == '__main__': main()
