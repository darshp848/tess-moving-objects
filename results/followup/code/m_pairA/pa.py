"""pa.py KEY [cloud.npz] [min_half]: apply the rule of m_pairA_rules.txt to one DECam exposure (all CCDs that touch the region). Writes res/KEY.json"""
import resource, sys, os, json, time, numpy as np, srch, im, orb
from concurrent.futures import ThreadPoolExecutor
D = '/home/user/pairA_data/'; os.makedirs(D + 'res', exist_ok=True); LIM = 5.99
W = dict(r=(21.2, 23.2), g=(21.8, 23.8), i=(20.9, 23.0), z=(20.7, 22.9)); BASE = dict(r=22.25, g=22.8, i=22.0, z=21.9)
night = lambda m: int(np.floor(m - .1)); TG = {t['key'] + t['ccd']: t for t in json.load(open(D + 'targets.json'))}


class Look:
    def __init__(s, key, ccd=None, cloud=None, half=None, minax=0.3, nmax=10, quiet=False):
        t = [v for v in TG.values() if v['key'] == key and (ccd is None or v['ccd'] == ccd)][0]; s.t = t; s.key = key; s.filt = t['filt']; s.dm = t['dm']; s.mjd = t['jd'] - 2400000.5
        if cloud:
            Z = np.load(cloud); r, d, _ = orb.seen(Z['X'], Z['V'], *orb.ctio(t['jd'])); s.ra, s.dec, e, c = orb.ell(r[:, 0], d[:, 0]); s.ra += e[:, 0].mean() / 3600 / np.cos(np.radians(s.dec)); s.dec += e[:, 1].mean() / 3600; w, U = np.linalg.eigh(c + np.eye(2) * .04); w = np.maximum(w, (minax / 2.447)**2); s.cov = U @ np.diag(w) @ U.T
        else: s.ra, s.dec, s.cov = t['ra'], t['dec'], np.array(t['cov'])
        s.cd = np.cos(np.radians(s.dec)); s.iv = np.linalg.inv(s.cov); s.ax = 2.447 * np.sqrt(np.linalg.eigvalsh(s.cov)); s.half = half or max(180., 2.2 * s.ax[1] + 60); c0 = (round(t['ra'], 3), round(t['dec'], 3)); s.c0 = c0      # cutouts are centred on the first prediction, so that they can be used again
        f = D + f'lists/set_{key}.json'
        if not os.path.exists(f):
            u = np.linalg.eigh(np.array(t['cov']))[1][:, 1] * 60; P = [(c0[0] + k * u[0] / 3600 / s.cd, c0[1] + k * u[1] / 3600) for k in (-1, 0, 1)]; Q = [(p, l) for p in P for l in ('ls-dr10', 'ls-dr11')]; S = {}
            with ThreadPoolExecutor(2) as ex:
                for r in ex.map(lambda q: im.listing(*q[0], q[1]), Q):
                    for x in r: S.setdefault((x['key'], x['ccd']), x)
            json.dump(list(S.values()), open(f, 'w'))
        S = json.load(open(f)); T = [x for x in S if x['key'] == key]; ot = [x for x in S if night(x['mjd']) != night(s.mjd)]; pr = {}
        for x in ot: pr.setdefault(x['key'], []).append(x)
        rank = lambda k: (pr[k][0]['filt'] not in 'gri', pr[k][0]['exptime'] < 60, pr[k][0]['filt'] != s.filt, pr[k][0]['key']); seen = {}; use = []
        for k in sorted(pr, key=rank):
            f_ = pr[k][0]['filt']; n_ = night(pr[k][0]['mjd'])
            if f_ == 'Y' or seen.get((f_, n_), 0) >= 1: continue
            seen[f_, n_] = 1; use.append(k)
            if len(use) >= nmax: break
        s.cat = srch.catalog(*c0, s.half + 20); m_ = s.cat['mag_' + s.filt]; s.clay = 'ls-dr10'
        if ((s.cat['type'] == 'PSF') & (m_ > 16.5) & (m_ < 21)).sum() < 10: s.cat = srch.catalog(*c0, s.half + 20, 'ls-dr11'); s.clay = 'ls-dr11'; print('  calibration stars from DR11')
        def load(q):
            x, dq = q
            for i in range(3):
                try: c = srch.Cut(x['lay'], x['id'], *c0, s.half, dq); break
                except Exception as e: err = e; time.sleep(3)
            else: print('  not loaded', x['key'], x['ccd'], type(err).__name__, str(err)[:80]); return None
            if not c.ok: return None
            c.calib(s.cat, x['filt']); c.meta = x
            if not dq:                                        # other nights: only the S/N map and the flux error are needed
                c.sn = c.sn.astype('f4'); c.fe = c.fe.astype('f4'); c.a = np.broadcast_to(np.float32(0), c.sn.shape)
                for k_ in ('bad', 'bg', 'sd', 'd', 'cov', 'fl', 'q'): setattr(c, k_, None)
            else: c.bg = None; c.a = c.a.astype('f4'); c.cov = None
            return c
        with ThreadPoolExecutor(1) as ex: s.C = [c for c in ex.map(load, [(x, True) for x in T]) if c]; s.O = [c for c in ex.map(load, [(x, False) for k in use for x in pr[k]]) if c and np.isfinite(c.zp)]
        s.win = tuple(v + s.dm for v in W[s.filt])
        if not quiet:
            print('==', key, s.filt, 'JD %.5f' % t['jd'], 'RA %.5f Dec %.5f' % (s.ra, s.dec), '95%% half axes %.1f x %.1f"' % tuple(s.ax), 'magnitude range %.1f to %.1f' % s.win, flush=True)
            print('  other nights:', [(c.meta['key'][4:10], c.meta['filt'], c.meta['ccd'], round(s.lim(c), 1)) for c in s.O])
            for c in s.C: print('  CCD', c.meta['ccd'], c.lay, 'stars', c.nstar, 'FWHM %.2f"' % (c.fw * srch.P), 'zp sd %.2f' % (c.zpsd if np.isfinite(c.zp) else np.nan), 'place against DR10', c.off.round(3), 'sd', round(c.offsd, 3), '5-sigma limit %.2f' % s.lim(c), 'flags' if c.q is not None else 'NO FLAGS', flush=True)

    def lim(s, c): return float(c.mag(5 * np.median(c.fe[np.isfinite(c.fe)])))
    def chi(s, e, n, o=(0, 0)): e = e - o[0]; n = n - o[1]; return s.iv[0, 0] * e * e + 2 * s.iv[0, 1] * e * n + s.iv[1, 1] * n * n

    def sources(s, c, lim=5.):
        x, y = c.peaks(lim); out = []; r, d = c.sky(x, y)
        for k in range(len(x)):
            q = dict(ccd=c.meta['ccd'], x=float(x[k]), y=float(y[k]), sn=float(c.sn[y[k], x[k]]), mag=float(c.mag(c.fl[y[k], x[k]])), ra=float(r[k] - c.off[0] / 3600 / s.cd), dec=float(d[k] - c.off[1] / 3600), w=np.nan)
            if s.win[0] - 1 < q['mag'] < s.win[1] + 1:
                g = c.gfit(x[k], y[k])
                if g: rr, dd = c.sky(g[0], g[1]); q.update(ra=float(rr - c.off[0] / 3600 / s.cd), dec=float(dd - c.off[1] / 3600), w=float(g[3] / c.fw))
            q['flag'] = int(c.q[y[k], x[k]]) if c.q is not None else -1; q['e'] = (q['ra'] - s.ra) * s.cd * 3600; q['n'] = (q['dec'] - s.dec) * 3600; out.append(q)
        return out

    def others_at(s, q):
        v = []; m = q['mag'] - srch.REL[s.filt]
        for o in s.O:
            a, fe = o.at(q['ra'] + o.off[0] / 3600 / s.cd, q['dec'] + o.off[1] / 3600)
            if np.isfinite(a) and m + srch.REL[o.meta['filt']] <= o.mag(5 * fe): v.append((round(float(a), 1), o.meta['key'][4:10], o.meta['filt']))
        return v

    def judge(s, q):
        why = []
        if not s.win[0] <= q['mag'] <= s.win[1]: why.append('mag')
        if not (.8 if q['flag'] == 5 else .7) <= q['w'] <= 1.4: why.append('width')
        r = np.hypot((s.cat['ra'] - q['ra']) * s.cd, s.cat['dec'] - q['dec']) * 3600; near = s.cat['mag_' + s.filt][r < 1.]; q['cat'] = float(near.min()) if len(near) else 99.
        if why: q['why'] = why; return q
        v = s.others_at(q); q['no'] = len(v); q['omax'] = max(a[0] for a in v) if v else np.nan; q['others'] = v
        if len(v) < 2: why.append('few images')
        if v and q['omax'] >= 3.5: why.append('there on other nights')
        q['strict'] = not why                                 # rule as first written
        if why == ['there on other nights'] and sum(a[0] < 3.5 for a in v) >= 2:                  # entry of 17:23 UTC: pixels flagged by the pipeline in the other-night image do not count
            fu = s.others_full(q); keep = [a for a in fu if a[0] < 3.5]; hi = [a for a in fu if a[0] >= 3.5]; keep += [] if all(s.flagged(a[3], q) for a in hi) else hi; q['masked'] = len(v) - len(keep); q['others'] = [a[:3] for a in keep]
            if len(keep) >= 2 and max(a[0] for a in keep) < 3.5: why = []
        q['why'] = why; return q

    def others_full(s, q):
        v = []; m = q['mag'] - srch.REL[s.filt]
        for o in s.O:
            a, fe = o.at(q['ra'] + o.off[0] / 3600 / s.cd, q['dec'] + o.off[1] / 3600)
            if np.isfinite(a) and m + srch.REL[o.meta['filt']] <= o.mag(5 * fe): v.append((round(float(a), 1), o.meta['key'][4:10], o.meta['filt'], o))
        return v

    def flagged(s, o, q):
        """is a pixel within 2 pixels of the place flagged by the pipeline in the other-night image o? One flag plane per CCD is fetched once."""
        if getattr(o, 'dqp', None) is None:
            f = f'{srch.CUT}{o.lay}_{o.cid}_{s.c0[0]}_{s.c0[1]}_{s.half:.0f}_dq.npy'
            if not os.path.exists(f):
                try: h = im.raw('dq', o.lay, o.cid); a = np.asarray(h[-1].data)[o.y0:o.y0 + o.sn.shape[0], o.x0:o.x0 + o.sn.shape[1]].astype('i1'); h.close(); np.save(f, a); os.remove(f'{im.D}{o.lay}_{o.cid}_dq.fits')
                except Exception as e: print('  no flags for', o.cid, type(e).__name__); np.save(f, np.zeros(o.sn.shape, 'i1'))
            o.dqp = np.load(f)
        X, Y = map(float, o.pix(q['ra'] + o.off[0] / 3600 / s.cd, q['dec'] + o.off[1] / 3600)); i, j = int(round(Y)), int(round(X)); return bool(np.isin(o.dqp[max(0, i - 2):i + 3, max(0, j - 2):j + 3], (1, 2, 3, 4, 5, 8)).any())

    def shifted(s, ok, nmax=200):
        rng = np.random.default_rng(1); L = np.linalg.cholesky(s.cov); u = rng.normal(size=(4000, 2)); u = u[(u**2).sum(1) < LIM][:300]; p = u @ L.T
        def cover(q):
            g = np.zeros(len(q), bool)
            for c in s.C: x, y = c.pix(s.ra + q[:, 0] / 3600 / s.cd, s.dec + q[:, 1] / 3600); g |= (x > 5) & (y > 5) & (x < c.a.shape[1] - 6) & (y < c.a.shape[0] - 6)
            return g.mean()
        good = cover(p); N = hit = 0
        for _ in range(20000):
            if N >= nmax: break
            o = rng.uniform(-s.half, s.half, 2)
            if s.chi(*o) < 24 or cover(p + o) < .7: continue
            N += 1; hit += any(s.chi(q['e'], q['n'], o) < LIM for q in ok)
        return hit, N, float(good)

    def run(s, show=6):
        s.A = [s.judge(q) for c in s.C for q in s.sources(c)]; ok = [q for q in s.A if not q['why']]; ins = [q for q in s.A if s.chi(q['e'], q['n']) < LIM]; hit, N, good = s.shifted(ok); ps = [q for q in ins if not q['why']]; sh0 = s.shifted([q for q in s.A if q.get('strict')])[0]
        print('  region on the CCDs %.2f;' % good, 'sources S/N>=5 on the cutout', len(s.A), 'in the region', len(ins), '; PASS in the region', len(ps), '; pass anywhere', len(ok), '; shifted regions with a pass %d of %d (rule as first written: in the region %d, shifted %d)' % (hit, N, sum(bool(q.get('strict')) for q in ins), sh0))
        for q in sorted(ps, key=lambda q: s.chi(q['e'], q['n'])): print('   PASS' + ('' if q.get('strict') else ' ONLY WITH THE FLAG ENTRY'), 'E %.1f N %.1f chi2 %.2f S/N %.1f mag %.2f width %.2f flag %d %s RA %.6f Dec %.6f cat %.1f others' % (q['e'], q['n'], s.chi(q['e'], q['n']), q['sn'], q['mag'], q['w'], q['flag'], q['ccd'], q['ra'], q['dec'], q['cat']), q['others'])
        near = [q for q in ins if q['why'] and 'there on other nights' not in q['why'] and s.win[0] - .5 <= q['mag'] <= s.win[1] + .5]
        for q in sorted(near, key=lambda q: s.chi(q['e'], q['n']))[:show]: print('   fails: %s E %.1f N %.1f S/N %.1f mag %.2f width %.2f flag %d RA %.6f Dec %.6f others' % (','.join(q['why']), q['e'], q['n'], q['sn'], q['mag'], q['w'], q['flag'], q['ra'], q['dec']), s.others_at(q)[:8])
        out = dict(key=s.key, filt=s.filt, jd=s.t['jd'], ra=s.ra, dec=s.dec, cov=s.cov.tolist(), passed=ps, inside=len(ins), anywhere=len(ok), shifted=[hit, N], shifted_strict=sh0, good=good, lim=[s.lim(c) for c in s.C], fwhm=[c.fw * srch.P for c in s.C], offsd=[c.offsd for c in s.C]); json.dump(out, open(D + f'res/{s.key}.json', 'w'), indent=1, default=float); return out


if __name__ == '__main__':
    for k in sys.argv[1].split(','): t0 = time.time(); Look(k, cloud=sys.argv[2] if len(sys.argv) > 2 else None, minax=1. if len(sys.argv) > 2 else .3).run(); print('  %.0f s, peak memory %.0f MB' % (time.time() - t0, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), flush=True)
