"""look.py NAME: apply the rule to one exposure. Region and image set from regions.json."""
import sys, json, numpy as np, srch, im, orb, time
from concurrent.futures import ThreadPoolExecutor
REG = json.load(open('/home/user/pairE_data/regions.json')); nm = sys.argv[1]; G = REG[nm]; ra, dec, cov, filt, key = G['ra'], G['dec'], np.array(G['cov']), G['filt'], G['key']; HALF = G.get('half', 300.); cd = np.cos(np.radians(dec)); iv = np.linalg.inv(cov); LIM = 5.99
chi = lambda e, n, o=(0, 0): iv[0, 0] * (e - o[0])**2 + 2 * iv[0, 1] * (e - o[0]) * (n - o[1]) + iv[1, 1] * (n - o[1])**2
# ---- image set
f = f'/home/user/pairE_data/lists/set_{nm}.json'
import os
if not os.path.exists(f):
    Q = [(p, l) for p in srch.points(ra, dec, HALF * .8) for l in ('ls-dr10', 'ls-dr11')]
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(lambda q: im.listing(*q[0], q[1]), Q))
    S = {}
    for r in R:
        for x in r:
            k = (x['key'], x['ccd'])
            if k not in S: S[k] = x
    json.dump(list(S.values()), open(f, 'w'))
S = json.load(open(f)); T = [x for x in S if x['key'] == key]; night = lambda m: int(np.floor(m - .1)); n0 = night(G['mjd']); others = [x for x in S if night(x['mjd']) != n0]
print(nm, key, 'CCDs of this exposure', [x['ccd'] for x in T], '| other nights: CCDs', len(others), 'exposures', len({x['key'] for x in others}), flush=True)
cat = srch.catalog(ra, dec, HALF + 20); mb = 'mag_' + filt; ccal = cat; dmb = 0.
if (cat[mb] < 90).sum() < 50: ccal = srch.catalog(ra, dec, HALF + 20, 'ls-dr11'); mb = 'mag_i'; dmb = -.1; print('DR10 has no', filt, 'here: zero point and width from DR11 stars, fixed-source test with DR10 i - 0.1')
def load(x, dq):
    for i in range(3):
        try: c = srch.Cut(x['lay'], x['id'], ra, dec, HALF, dq); break
        except Exception as e: err = e; time.sleep(3)
    else: print('  not loaded', x['key'], x['ccd'], type(err).__name__, str(err)[:80]); return None
    if not c.ok: return None
    c.calib(ccal, x['filt']); c.meta = x; return c
with ThreadPoolExecutor(3) as ex: C = [c for c in ex.map(lambda x: load(x, True), T) if c]
mx = G.get('max_others', 24); pr = {}
for x in sorted(others, key=lambda x: abs(ord(x['filt'][0]) - ord(filt))): pr.setdefault(x['key'], []).append(x)
use = [x for k in list(pr)[:mx] for x in pr[k]]
with ThreadPoolExecutor(3) as ex: Ot = [c for c in ex.map(lambda x: load(x, False), use) if c and np.isfinite(c.zp)]
print('  images of other nights in use', len(Ot), [(c.meta['key'][4:10], c.meta['filt'], round(float(c.mag(5 * np.median(c.fe[np.isfinite(c.fe)]))), 1)) for c in Ot], flush=True)
for c in C: print('  target CCD', c.meta['ccd'], 'stars', c.nstar, 'FWHM %.2f"' % (c.fw * srch.P), 'zp %.2f +- %.2f' % (c.zp, c.zpsd), 'place offset to DR10', c.off.round(3), '+-', round(c.offsd, 3), '5-sigma limit %.2f' % c.mag(5 * np.median(c.fe[np.isfinite(c.fe)])))
MAG = dict(i=(20., 22.), z=(20., 22.), r=(20.5, 22.1), g=(21.2, 22.9), Y=(19.8, 21.8))[filt]


def sources(c, extra=None):
    """all sources of S/N >= 5 with every quantity of the rule"""
    x, y = c.peaks(5.); out = []
    r, d = c.sky(x, y); r = r - c.off[0] / 3600 / cd; d = d - c.off[1] / 3600
    for k in range(len(x)):
        s = dict(ccd=c.meta['ccd'], x=float(x[k]), y=float(y[k]), sn=float(c.sn[y[k], x[k]]), mag=float(c.mag(c.fl[y[k], x[k]])), ra=float(r[k]), dec=float(d[k]))
        g = c.gfit(x[k], y[k])
        if g: rr, dd = c.sky(g[0], g[1]); s.update(ra=float(rr - c.off[0] / 3600 / cd), dec=float(dd - c.off[1] / 3600), w=g[3] / c.fw)
        else: s['w'] = np.nan
        s['flag'] = int(c.q[y[k], x[k]]) if c.q is not None else -1; s['e'] = (s['ra'] - ra) * cd * 3600; s['n'] = (s['dec'] - dec) * 3600; out.append(s)
    return out


def others_at(s):
    v = []
    m = s['mag'] - srch.REL[filt]
    for o in Ot:
        q, fe = o.at(s['ra'] + o.off[0] / 3600 / cd, s['dec'] + o.off[1] / 3600)
        if np.isfinite(q) and m + srch.REL[o.meta['filt']] <= o.mag(5 * fe): v.append((q, o.meta['key'], o.meta['filt']))
    return v


def judge(s):
    why = []
    if not MAG[0] <= s['mag'] <= MAG[1]: why.append('mag')
    if not (.8 if s['flag'] == 5 else .7) <= s['w'] <= 1.4: why.append('width')
    r = np.hypot((cat['ra'] - s['ra']) * cd, cat['dec'] - s['dec']) * 3600; near = cat[mb][r < 1.] + dmb; s['cat'] = float(near.min()) if len(near) else 99.
    if s['cat'] < s['mag'] + 1: why.append('catalog')
    if why: s['why'] = why; return s                      # cheap tests first
    v = others_at(s); s['no'] = len(v); s['omax'] = max([q[0] for q in v]) if v else np.nan
    if len(v) < 2: why.append('few images')
    elif s['omax'] >= 3.5: why.append('there on other nights')
    s['why'] = why; return s


if __name__ == '__main__':
    A = [judge(s) for c in C for s in sources(c)]; ok = [s for s in A if not s['why']]; ins = [s for s in A if chi(s['e'], s['n']) < LIM]
    print('  sources S/N >= 5 on the cutout', len(A), '; pass 1 to 3 anywhere', len(ok))
    # share of the region that is on good pixels
    rng = np.random.default_rng(1); L = np.linalg.cholesky(cov); u = rng.normal(size=(4000, 2)); u = u[(u**2).sum(1) < LIM][:3000]; p = u @ L.T; oc = np.zeros(len(p), bool)
    for c in C:
        x, y = c.pix(ra + p[:, 0] / 3600 / cd, dec + p[:, 1] / 3600); i, j = np.round(y).astype(int), np.round(x).astype(int); g = (i >= 0) & (j >= 0) & (i < c.a.shape[0]) & (j < c.a.shape[1]); oc[g] |= np.isfinite(c.sn[i[g], j[g]])
    print('  weight of the region on good pixels %.2f' % oc.mean()); print('  IN THE REGION: sources', len(ins), ', passing', sum(not s['why'] for s in ins))
    for s in sorted(ins, key=lambda s: chi(s['e'], s['n'])): print('    E %.1f N %.1f chi2 %.2f S/N %.1f mag %.2f width %.2f flag %d cat %.1f others %s max %s %s RA %.6f Dec %.6f %s' % (s['e'], s['n'], chi(s['e'], s['n']), s['sn'], s['mag'], s['w'], s['flag'], s['cat'], s.get('no'), None if 'omax' not in s else round(s['omax'], 1), s['ccd'], s['ra'], s['dec'], 'PASS' if not s['why'] else 'fails: ' + ','.join(s['why'])))
    # shifted regions
    N = 0; hit = 0; tot = 0; rmax = HALF * .95
    for _ in range(20000):
        if N >= 200: break
        o = rng.uniform(-rmax, rmax, 2)
        if chi(*o) < 24: continue
        q = p[:300] + o; cvr = np.zeros(len(q), bool)
        for c in C: x, y = c.pix(ra + q[:, 0] / 3600 / cd, dec + q[:, 1] / 3600); cvr |= (x > 5) & (y > 5) & (x < c.a.shape[1] - 6) & (y < c.a.shape[0] - 6)
        if cvr.mean() < .7: continue
        N += 1; h = [s for s in ok if chi(s['e'], s['n'], o) < LIM]; hit += bool(h); tot += len(h)
    print('  shifted regions with a passing source: %d of %d' % (hit, N))
    json.dump(dict(region=G, inside=ins, passing_anywhere=ok, shifted=[hit, N], good_share=float(oc.mean())), open(f'/home/user/pairE_data/res_{nm}.json', 'w'), indent=1, default=float)
