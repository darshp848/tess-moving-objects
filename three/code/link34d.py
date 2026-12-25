"""A34, September 2018: chains over nights (test 2 of three/pred/A34.md). link34b.py true | moved K N"""
import os, sys, glob, json, numpy as np, warnings; warnings.filterwarnings('ignore')
import core, ours, path, imgs, tie; from astropy.wcs import WCS; from astropy.io import fits; from scipy.stats import chi2 as X2
S = os.environ['S']; OA = json.load(open(S + '/ours0.json'))['A34']; J = json.load(open('../positions.json')); H, _ = path.H0('A34', OA, J); BASE = ours.ground([p for p in J['A34']['positions'] if p.get('session') != 'three-1']) + ours.tess('A34'); F = np.array(OA['F']); o0 = np.array(OA['o0']); p0 = np.array(OA['p']); t0 = OA['epoch']; MAX = 11.8 * 2.25
class C_: pass
def load():
    out = []
    for f in sorted(glob.glob(S + '/q/s34/*.npz')):
        z = np.load(f); c = C_(); c.name = os.path.basename(f)[:-4]; c.R = z['R']; c.M = z['M']; c.w = WCS(fits.Header.fromstring(str(z['wcs']))); c.B = z['B']; c.d0 = float(z['d0']); c.shape = tuple(z['shape']); c.mjd = float(z['mjd']); c.lim = float(z['lim']); c.band = str(z['band']); c.night = int(c.mjd - .1); c.k = z['corners']; out.append(c)
    return out
def topix(c, ra, de):
    p = c.w.all_world2pix(np.c_[ra, de], 0, quiet=True)
    for _ in range(2): d = np.c_[np.ones(len(p)), (p[:, 0] - c.shape[1] / 2) / 1000, (p[:, 1] - c.shape[0] / 2) / 1000] @ c.B / 3600; p = c.w.all_world2pix(np.c_[ra - d[:, 0] / np.cos(np.radians(c.d0)), de - d[:, 1]], 0, quiet=True)
    return p
def moving(CH):
    """per chip: sources of the right brightness and shape that no chip of another night shows within 1 arcsec; fixed test where a chip of another night covers"""
    tot = {}
    for c in CH:
        q = path.geom(OA, [c.mjd + 2400000.5], 'W84')[0]; m0 = H + q['dm'] + path.COL[c.band]; r = c.R; sh = np.where(r[:, 2] >= 8, (r[:, 4] >= .7) & (r[:, 4] <= 1.4) & (r[:, 5] <= 1.6), (r[:, 4] >= .5) & (r[:, 4] <= 1.6) & (r[:, 5] <= 2.2)); r = r[sh & (abs(r[:, 3] - m0) <= 1)]; fixed = np.zeros(len(r), bool); cov = np.zeros(len(r), int)
        for d in CH:
            if d.night == c.night: continue
            x = topix(d, r[:, 0], r[:, 1]); i, j = np.rint(np.nan_to_num(x, nan=-99)).astype(int).T; on = (i > 5) & (i < d.shape[1] - 5) & (j > 5) & (j < d.shape[0] - 5); v = np.full(len(r), -9.); v[on] = d.M[j[on], i[on]]; ok = v > -5; cov += ok; fixed |= ok & (v >= 3.5)
        c.S = r[~fixed & (cov > 0)]; c.nocov = int((~fixed & (cov == 0)).sum()); tot.setdefault((c.night, c.band), [0, 0, 0]); t = tot[(c.night, c.band)]; t[0] += 1; t[1] += len(c.S); t[2] += c.nocov
    return tot
def data(ra, de, mjd, sig): j = np.atleast_1d(mjd) + 2400000.5; return core.Set(core.utc2tdb(j), core.ground(j, 'W84'), core.unit(np.atleast_1d(ra), np.atleast_1d(de)), np.atleast_1d(sig).astype(float))
def refit(D, st): return core.lm(np.array(st, float), F, o0, t0, *(BASE + D).args(), 25)
fr = C_(); fr.F, fr.o0, fr.t0 = F, o0, t0
# draws along the long axis: starts for the fits
rng = np.random.default_rng(1); V = np.array(OA['cov']); Dg = np.sqrt(np.diag(V)); DR = p0 + rng.multivariate_normal(np.zeros(6), V / np.outer(Dg, Dg) * 2.25, 6000) * Dg; ST = {}
def sky(ps, mjd): t = core.utc2tdb([mjd + 2400000.5]); ob = core.ground([mjd + 2400000.5], 'W84'); U = np.array([core.look(core.tostate(p, F, o0), t0, t, ob, core.P, core.MASS)[0] for p in ps]); return np.degrees(np.arctan2(U[:, 1], U[:, 0])) % 360, np.degrees(np.arcsin(U[:, 2] / np.linalg.norm(U, axis=1)))
def search(CH, off=(0., 0.), start=(58372, 58368, 58370), verbose=False):
    """off: common shift of all sources (deg on the sky)"""
    chains = []; two = []; ntry = 0; cd = np.cos(np.radians(13.7))
    for n0 in start:
        for c in CH:
            if c.night != n0 or c.band == 'z' or not len(c.S): continue
            if c.name not in ST: ST[c.name] = sky(DR, c.mjd)
            a, d = ST[c.name]
            for s in c.S:
                ra, de = s[0] + off[0] / cd, s[1] + off[1]; q = np.hypot((a - ra) * cd, d - de) * 3600; i = np.argsort(q)[:1]
                if q[i[0]] > 100: continue
                ntry += 1; D = data(ra, de, c.mjd, .2); p, ch, ok = refit(D, DR[i[0]])
                if not np.isfinite(ch) or ch - OA['chi2'] > MAX: continue
                Vv = ours.cov(p, BASE + D, fr); o = dict(p=p, F=F, o0=o0, cov=Vv, epoch=t0); L = [(c, s, 0.)]; nights = {c.night}; um = sorted({e.mjd for e in CH}); GG = dict(zip(um, ours.place(o, np.array(um) + 2400000.5, 'W84')))
                for e in CH:
                    if e.night == c.night and e.name.split('-')[1] == c.name.split('-')[1]: continue
                    if not len(e.S): continue
                    if (e.name, 'c') not in ST: ST[(e.name, 'c')] = (e.k[:, 0].min(), e.k[:, 0].max(), e.k[:, 1].min(), e.k[:, 1].max())
                    b = ST[(e.name, 'c')]; g = GG[e.mjd]; r_, d_ = g['ra'] - off[0] / cd, g['dec'] - off[1]
                    if not (b[0] - .01 < r_ < b[1] + .01 and b[2] - .01 < d_ < b[3] + .01): continue
                    z = np.hypot((e.S[:, 0] - r_) * cd, e.S[:, 1] - d_) * 3600; k = int(z.argmin())
                    if z[k] < max(3 * g['long'], 1.0) and z[k] < 6: L.append((e, e.S[k], z[k])); nights.add(e.night)
                if len(nights) >= 2:
                    D2 = data([x[1][0] + off[0] / cd for x in L], [x[1][1] + off[1] for x in L], [x[0].mjd for x in L], [max(.15, x[1][6]) for x in L]); p2, ch2, _ = refit(D2, p); pr = float(X2.sf(ch2 - 0, OA['dof'] + 4 + 2 * len(L))) if np.isfinite(ch2) else 0.
                    if pr >= .01: (chains if len(nights) >= 3 else two).append(dict(nights=sorted(nights), images=[x[0].name for x in L], sep=[round(float(x[2]), 2) for x in L], src=[[round(float(v), 6) for v in x[1][:7]] for x in L], chi2=round(float(ch2), 1), p=round(pr, 3), dchi=round(float(ch - OA['chi2']), 1)))
    return chains, two, ntry
if __name__ == '__main__':
    CH = load(); T = moving(CH); OUT = [(350.823254, -13.465600), (350.661465, -13.584770), (350.661653, -13.584673), (350.496273, -13.704038), (350.323608, -13.826097), (350.323364, -13.826300), (350.323726, -13.826034)]
    for c in CH: c.S = c.S[[min(np.hypot((s[0] - a) * .97, s[1] - d) * 3600 for a, d in OUT) > .8 for s in c.S]] if len(c.S) else c.S
    if sys.argv[1] == 'true':
        print(len(CH), 'chips; night, band: chips, moving sources, sources that no other night covers'); [print('  ', k, v) for k, v in sorted(T.items())]; import time; t = time.time(); c, w, n = search(CH); print('starts', n, 'chains on 3+ nights', len(c), 'on 2 nights', len(w), '%.0f s' % (time.time() - t)); [print(json.dumps(x)) for x in sorted(c, key=lambda x: -len(x['images']))[:6]]; print('two nights:'); [print(json.dumps(x)[:420]) for x in sorted(w, key=lambda x: (-len(x['images']), x['chi2']))[:6]]; json.dump(dict(chains=c, two=w), open(S + '/q/link34_out_true.json', 'w'))
    else:
        k, n = int(sys.argv[2]), int(sys.argv[3]); rg = np.random.default_rng(11); res = []
        for i in range(120):
            r, f = rg.uniform(1, 20) / 60, rg.uniform(0, 2 * np.pi)
            if i % n != k: continue
            c, w, m = search(CH, (r * np.cos(f), r * np.sin(f))); res.append((len(c), len(w), m, max([len(x['images']) for x in c + w] or [0]))); print(i, res[-1], flush=True)
        json.dump(res, open(f'{S}/q/link34_out_{k}.json', 'w'))
