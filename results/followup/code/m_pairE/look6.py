"""look6.py KEY: wide regions, entry of 18:08 in m_pairE_rules.txt. One comparison image in memory at a time."""
import resource, sys; resource.setrlimit(resource.RLIMIT_AS, (2_000_000_000,) * 2)
import os, json, gc, copy, numpy as np, srch, im, inj_star
from scipy.ndimage import shift as sh
REG = json.load(open('/home/user/pairE_data/' + os.environ.get('REG', 'regions13.json'))); KEYS = sys.argv[1:]; LIM = 5.99; HALF = float(os.environ['HALF']); NO = int(os.environ.get('NO', 12)); G0 = REG[KEYS[0]]; ra0, de0 = G0['ra'], G0['dec']; night = lambda m: int(np.floor(m - .1)); n0 = night(G0['mjd']); BR = 'griz'
S = {}
for p in [(ra0, de0)] + [(ra0 + i * HALF * .65 / 3600 / np.cos(np.radians(de0)), de0 + j * HALF * .4 / 3600) for i in (-1, 1) for j in (-1, 1)]:
    for l in ('ls-dr10', 'ls-dr11'):
        for x in im.listing(*p, l): S.setdefault((x['key'], x['ccd']), x)
OT = {}
for x in sorted((x for x in S.values() if night(x['mjd']) != n0 and x['filt'][0] in BR), key=lambda x: (abs(BR.find(x['filt'][0]) - BR.find(G0['filt'])), -x['exptime'])): OT.setdefault(x['key'], []).append(x)
OT = [x for k in list(OT)[:NO] for x in OT[k]]; cat = srch.catalog(ra0, de0, HALF + 30); ccal = cat
if (cat['mag_' + G0['filt']] < 90).sum() < 50: ccal = srch.catalog(ra0, de0, HALF + 30, 'ls-dr11')
RNG = dict(z=(20., 22.7), r=(20.5, 23.3)); MAIN = dict(z=22.0, r=22.1); MG = (20.8, 21.3, 21.8, 22.3, 22.8); NEED = dict(g=22.8, r=22.3, i=22.0, z=21.8)
def load(x, dq):
    try: c = srch.Cut(x['lay'], x['id'], ra0, de0, HALF, dq)
    except Exception as e: print('  not loaded', x['key'], x['ccd'], type(e).__name__, str(e)[:80]); return None
    if not c.ok: return None
    c.calib(ccal, x['filt']); c.meta = x; c.bg = c.cov = None; return c
class Exp:
    def __init__(s, k):
        G = REG[k]; s.k, s.G, s.ra, s.dec, s.f = k, G, G['ra'], G['dec'], G['filt']; s.cd = np.cos(np.radians(s.dec)); s.cov = np.array(G['cov']) + np.eye(2); s.iv = np.linalg.inv(s.cov); s.L = np.linalg.cholesky(s.cov); s.C = [c for c in (load(x, True) for x in S.values() if x['key'] == k) if c is not None and np.isfinite(c.zp)]
        s.lim = max([c.mag(5 * np.median(c.fe[np.isfinite(c.fe)])) for c in s.C] or [0])
    def chi(s, e, n, o=(0, 0)): e = e - o[0]; n = n - o[1]; return s.iv[0, 0] * e**2 + 2 * s.iv[0, 1] * e * n + s.iv[1, 1] * n**2
    def src(s, c, near=None):
        x, y = c.peaks(5.); r, d = c.sky(x, y); out = []
        if near is not None: g = np.array([np.hypot((r - s.ra) * s.cd * 3600 - q[0], (d - s.dec) * 3600 - q[1]) < 2.5 for q in near]).any(0); x, y, r, d = x[g], y[g], r[g], d[g]
        for k in range(len(x)):
            g = c.gfit(x[k], y[k]); rr, dd = (c.sky(g[0], g[1]) if g else (r[k], d[k])); rr = float(rr - c.off[0] / 3600 / s.cd); dd = float(dd - c.off[1] / 3600); q = dict(exp=s.k, f=s.f, ccd=c.meta['ccd'], sn=float(c.sn[y[k], x[k]]), mag=float(c.mag(c.fl[y[k], x[k]])), ra=rr, dec=dd, w=g[3] / c.fw if g else np.nan, flag=int(c.q[y[k], x[k]]) if c.q is not None else -1, e=(rr - s.ra) * s.cd * 3600, n=(dd - s.dec) * 3600); q['why'] = w = []
            if not RNG[s.f][0] <= q['mag'] <= RNG[s.f][1]: w.append('mag')
            if not (.8 if q['flag'] == 5 else .7) <= q['w'] <= 1.4: w.append('width')
            t = np.hypot((cat['ra'] - rr) * s.cd, cat['dec'] - dd) * 3600 < 1.; q['cat'] = float(cat['mag_any'][t].min()) if t.any() else 99.; out.append(q)
        return out
def others(L):
    for q in L: q['v'] = []
    n = 0
    for x in OT:
        o = load(x, False)
        if o is None or not np.isfinite(o.zp): continue
        n += 1
        for q in L:
            cd = np.cos(np.radians(q['dec'])); a, fe = o.at(q['ra'] + o.off[0] / 3600 / cd, q['dec'] + o.off[1] / 3600)
            if np.isfinite(a) and q['mag'] - srch.REL[q['f']] + srch.REL[x['filt']] <= o.mag(5 * fe): q['v'].append((round(a, 1), x['key'][4:], x['filt']))
        del o; gc.collect()
    for q in L:
        if len(q['v']) < 2: q['why'].append('few images')
        elif max(t[0] for t in q['v']) >= 3.5: q['why'].append('there on other nights')
    return n
if __name__ == '__main__':
    ES = [Exp(k) for k in KEYS]; A = {e.k: [q for c in e.C for q in e.src(c)] for e in ES}; INJ = []; rng = np.random.default_rng(5)
    for rd in range(int(os.environ['ROUNDS'])):                                       # artificial stars, the same orbit offsets in all exposures of the night
        for m in MG:
            P = []
            while len(P) < int(os.environ['PER']):
                z = ES[0].L @ rng.normal(size=2)
                if ES[0].chi(*z) < LIM and all(np.hypot(*(z - v)) > 7 for v in P): P.append(z)
                elif rng.random() < .05: break
            for e in ES:
                mm = m + srch.REL[e.f] - srch.REL['i']; done = set()
                for c in e.C:
                    st, _ = inj_star.star(c, ccal, 'mag_' + e.f, e.cd); b = copy.copy(c); b.d = c.d.copy(); put = []
                    for z, q in enumerate(P):
                        x, y = map(float, c.pix(e.ra + (q[0] + c.off[0]) / 3600 / e.cd, e.dec + (q[1] + c.off[1]) / 3600)); i, j = int(round(y)), int(round(x))
                        if min(i, j) < 15 or i > c.a.shape[0] - 16 or j > c.a.shape[1] - 16 or z in done: continue
                        t = sh(st, (y - i, x - j), order=3) * 10**(-.4 * (mm - c.zp)); t = t + rng.normal(size=t.shape) * np.sqrt(np.maximum(t, 0) / 3.7); b.d[i - 14:i + 15, j - 14:j + 15] += np.where(c.bad[i - 14:i + 15, j - 14:j + 15], 0, t); put.append((z, q)); done.add(z)
                    if not put: continue
                    b.filter(); sr = e.src(b, [q for _, q in put])
                    for z, q in put:
                        h = [u for u in sr if np.hypot(u['e'] - q[0], u['n'] - q[1]) < .8]; u = max(h, key=lambda u: u['sn']) if h else dict(why=['not found'], exp=e.k, f=e.f); u['id'] = (m, rd, z); INJ.append(u)
                    del b
            gc.collect()
    T = [q for a in A.values() for q in a if not q['why']] + [q for q in INJ if not q['why']]; no = others(T); print('night', [e.k for e in ES], 'comparison images', no)
    res = {}
    for e in ES:
        ins = [q for q in A[e.k] if e.chi(q['e'], q['n']) < LIM]; ok = [q for q in A[e.k] if not q['why']]; okm = [q for q in ok if q['mag'] <= MAIN[e.f]]; hit = hitm = N = 0; ph = rng.uniform(0, 2 * np.pi, 80); U = (e.L @ (np.sqrt(LIM * rng.random(80)) * np.array([np.cos(ph), np.sin(ph)]))).T
        for _ in range(60000):
            o = rng.uniform(-HALF, HALF, 2)
            if e.chi(*o) < 24: continue
            on = np.zeros(80, bool)
            for c in e.C: x, y = c.pix(e.ra + (U[:, 0] + o[0]) / 3600 / e.cd, e.dec + (U[:, 1] + o[1]) / 3600); on |= (x > 3) & (y > 3) & (x < c.a.shape[1] - 4) & (y < c.a.shape[0] - 4)
            if on.mean() < .9: continue
            N += 1; hit += any(e.chi(q['e'], q['n'], o) < LIM for q in ok); hitm += any(e.chi(q['e'], q['n'], o) < LIM for q in okm)
            if N == 200: break
        print('   MAIN range: passing in the region %d, on the cut %d, shifted %d of %d' % (sum(not q['why'] and q['mag'] <= MAIN[e.f] for q in ins), len(okm), hitm, N), '| share of the region on usable pixels %.2f' % np.mean([any(0 <= int(b) < c.a.shape[0] and 0 <= int(a) < c.a.shape[1] and np.isfinite(c.sn[int(b), int(a)]) for c in e.C for a, b in [c.pix(e.ra + u[0] / 3600 / e.cd, e.dec + u[1] / 3600)]) for u in U]))
        print('%s %s CCDs %s FWHM %.2f" limit %.2f (%s) sources in the region %d, passing %d; passing anywhere on the cut %d; shifted regions passing %d of %d' % (e.k, e.f, [c.meta['ccd'] for c in e.C], np.min([c.fw for c in e.C]) * srch.P if e.C else np.nan, e.lim, 'counts' if e.lim >= NEED[e.f] else 'TOO SHALLOW', len(ins), sum(not q['why'] for q in ins), len(ok), hit, N)); mt = {m: [q for q in INJ if q['exp'] == e.k and q['id'][0] == m] for m in MG}; print('   artificial stars', {'%s %.1f' % (e.f, m + srch.REL[e.f] - srch.REL['i']): '%d of %d' % (sum(not q['why'] for q in v), len(v)) for m, v in mt.items()}, 'losses', {w: sum(w in q['why'] for v in mt.values() for q in v) for w in ('not found', 'mag', 'width', 'there on other nights', 'few images')})
        for q in sorted(ins, key=lambda q: e.chi(q['e'], q['n'])):
            if q['why'] and (q['why'][0] in ('mag', 'there on other nights') or np.isnan(q['w'])): continue
            print('   E %6.1f N %6.1f chi2 %.2f S/N %.1f mag %.2f width %.2f cat %.1f %s RA %.6f Dec %.6f' % (q['e'], q['n'], e.chi(q['e'], q['n']), q['sn'], q['mag'], q['w'], q['cat'], 'PASS' if not q['why'] else ','.join(q['why']), q['ra'], q['dec']), sorted(q.get('v', []), reverse=True)[:3])
        res[e.k] = dict(limit=float(e.lim), region=e.G, inside=ins, passing=ok, shifted=[hit, N], shifted_main=[hitm, N], nother=no, injected={str(m): [sum(not q['why'] for q in v), len(v)] for m, v in mt.items()})
    json.dump(res, open(f'/home/user/pairE_data/res6_{KEYS[0]}.json', 'w'), indent=1, default=float); print('peak GB %.2f' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6))
