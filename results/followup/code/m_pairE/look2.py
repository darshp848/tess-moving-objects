"""look2.py NAME [inj]: same rule as look.py, but only one image of another night is held in memory at a time, and a hard memory limit is set."""
import resource, sys; resource.setrlimit(resource.RLIMIT_AS, (2_300_000_000, 2_300_000_000))
import os, json, gc, time, copy, numpy as np, srch, im, inj_star
from scipy.ndimage import shift as sh
REG = json.load(open('/home/user/pairE_data/regions.json')); LIM = 5.99


class Field:
    def __init__(s, nm, mx=16):
        G = REG[nm]; s.nm, s.G = nm, G; s.ra, s.dec, s.cov, s.filt, s.key = G['ra'], G['dec'], np.array(G['cov']), G['filt'], G['key']; s.HALF = G.get('half', 300.); s.cd = np.cos(np.radians(s.dec)); s.iv = np.linalg.inv(s.cov); f = f'/home/user/pairE_data/lists/set_{nm}.json'
        if not os.path.exists(f):
            S = {}
            for p in srch.points(s.ra, s.dec, s.HALF * .8):
                for l in ('ls-dr10', 'ls-dr11'):
                    for x in im.listing(*p, l): S.setdefault((x['key'], x['ccd']), x)
            json.dump(list(S.values()), open(f, 'w'))
        S = json.load(open(f)); night = lambda m: int(np.floor(m - .1)); n0 = night(G['mjd']); T = [x for x in S if x['key'] == s.key]; ot = [x for x in S if night(x['mjd']) != n0]
        s.cat = srch.catalog(s.ra, s.dec, s.HALF + 20); s.mb = 'mag_' + s.filt; s.ccal = s.cat; s.dmb = 0.
        if (s.cat[s.mb] < 90).sum() < 50: s.ccal = srch.catalog(s.ra, s.dec, s.HALF + 20, 'ls-dr11'); s.mb = 'mag_i'; s.dmb = -.1
        pr = {}
        for x in sorted(ot, key=lambda x: (abs('griz'.find(x['filt'][0]) - 'griz'.find(s.filt)), -x['exptime'])): pr.setdefault(x['key'], []).append(x)
        s.ot = [x for k in list(pr)[:mx] for x in pr[k]]; s.C = [c for c in (s.load(x, True) for x in T) if c is not None]; s.MAG = dict(i=(20., 22.), z=(20., 22.), r=(20.5, 22.1), g=(21.2, 22.9))[s.filt]
    def load(s, x, dq):
        try: c = srch.Cut(x['lay'], x['id'], s.ra, s.dec, s.HALF, dq)
        except Exception as e: print('  not loaded', x['key'], x['ccd'], type(e).__name__, str(e)[:80]); return None
        if not c.ok: return None
        c.calib(s.ccal, x['filt']); c.meta = x
        for k in ('bg', 'cov'): setattr(c, k, None)
        return c
    def chi(s, e, n, o=(0, 0)): e = e - o[0]; n = n - o[1]; return s.iv[0, 0] * e**2 + 2 * s.iv[0, 1] * e * n + s.iv[1, 1] * n**2
    def sources(s, c):
        x, y = c.peaks(5.); r, d = c.sky(x, y); r = r - c.off[0] / 3600 / s.cd; d = d - c.off[1] / 3600; out = []
        for k in range(len(x)):
            q = dict(ccd=c.meta['ccd'], sn=float(c.sn[y[k], x[k]]), mag=float(c.mag(c.fl[y[k], x[k]])), ra=float(r[k]), dec=float(d[k]), flag=int(c.q[y[k], x[k]]) if c.q is not None else -1); g = c.gfit(x[k], y[k])
            if g: rr, dd = c.sky(g[0], g[1]); q.update(ra=float(rr - c.off[0] / 3600 / s.cd), dec=float(dd - c.off[1] / 3600), w=g[3] / c.fw)
            else: q['w'] = np.nan
            q['e'] = (q['ra'] - s.ra) * s.cd * 3600; q['n'] = (q['dec'] - s.dec) * 3600; q['why'] = w = []
            if not s.MAG[0] <= q['mag'] <= s.MAG[1]: w.append('mag')
            if not (.8 if q['flag'] == 5 else .7) <= q['w'] <= 1.4: w.append('width')
            t = np.hypot((s.cat['ra'] - q['ra']) * s.cd, s.cat['dec'] - q['dec']) * 3600 < 1.; q['cat'] = float((s.cat[s.mb][t] + s.dmb).min()) if t.any() else 99.
            if q['cat'] < q['mag'] + 1: w.append('catalog')
            out.append(q)
        return out
    def others(s, L):
        """adds to every source the S/N at its place in all deep enough images of other nights"""
        for q in L: q['v'] = []
        for x in s.ot:
            o = s.load(x, False)
            if o is None or not np.isfinite(o.zp): continue
            for q in L:
                a, fe = o.at(q['ra'] + o.off[0] / 3600 / s.cd, q['dec'] + o.off[1] / 3600)
                if np.isfinite(a) and q['mag'] - srch.REL[s.filt] + srch.REL[x['filt']] <= o.mag(5 * fe): q['v'].append((round(a, 1), x['key'][4:], x['filt']))
            del o; gc.collect()
        for q in L:
            if len(q['v']) < 2: q['why'].append('few images')
            elif max(t[0] for t in q['v']) >= 3.5: q['why'].append('there on other nights')


if __name__ == '__main__':
    F = Field(sys.argv[1]); print(F.nm, F.key, [(c.meta['ccd'], 'FWHM %.2f"' % (c.fw * srch.P), 'limit %.2f' % c.mag(5 * np.median(c.fe[np.isfinite(c.fe)]))) for c in F.C], 'images of other nights', len(F.ot), flush=True)
    A = [q for c in F.C for q in F.sources(c)]; ck = [q for q in A if not q['why']]; F.others(ck); ok = [q for q in ck if not q['why']]; ins = [q for q in A if F.chi(q['e'], q['n']) < LIM]
    print('sources', len(A), 'pass anywhere', len(ok), '| in the region', len(ins), 'passing', sum(not q['why'] for q in ins)); [print('   not in DR10 or not rejected by it: E %.1f N %.1f chi2 %.2f S/N %.1f mag %.2f width %.2f flag %d RA %.6f Dec %.6f' % (q['e'], q['n'], F.chi(q['e'], q['n']), q['sn'], q['mag'], q['w'], q['flag'], q['ra'], q['dec']), 'PASS' if not q['why'] else q['why'], sorted(q.get('v', []), reverse=True)[:5]) for q in ins if q['cat'] > 90 or not q['why']]
    json.dump(dict(region=F.G, inside=ins, passing=ok), open(f'/home/user/pairE_data/res2_{F.nm}.json', 'w'), indent=1, default=float); print('peak memory GB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)
