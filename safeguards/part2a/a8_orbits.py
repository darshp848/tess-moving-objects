"""The three orbit sets of the A8 tests, made again, because the .npy files of the published runs were not saved.
The published orb.py and post.py are run unchanged but for their folder. Written to dl2a/a8/: post0.npy (TESS Sector 2 only,
rule 1), j44.npy (adds the ZTF place of Sept 2018, S43, S44; rule 8, 2021), j21.npy (adds the ZTF places of 2021; rule 11, 2020).
Difference: the ZTF place of Sept 2018 is the one in the table of s2peak.md (one point, 3/sqrt(3) arcsec) and not three points
of 3 arcsec on the lost orbit post2_best."""
import net, sys, os, json, numpy as np, requests, types
W = net.W + 'a8/'; os.makedirs(W, exist_ok=True); os.chdir(W); S = net.LEAD + 'results/records/scratch/s2/'
for s, mid in ((2, 2458368.0), (43, 2459486.0), (44, 2459511.5)):       # TESS places from JPL Horizons (same call as search/known.py, without listing the frames)
    f = net.W + f'known/tess_s{s:04}.npy'
    if not os.path.exists(f):
        q = dict(format='text', COMMAND="'-95'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'", START_TIME=f"'JD{mid-17}'", STOP_TIME=f"'JD{mid+17}'", STEP_SIZE="'1h'", VEC_TABLE="'1'", CSV_FORMAT="'YES'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'")
        r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', q, timeout=60, headers=net.UA).text; rows = [l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
        np.save(f, np.array([[float(c[0]) - 2457000] + [float(v) for v in c[2:5]] for c in rows]))
src = open(S + 'orb.py').read(); i = src.index("W='/tmp"); j = src.index('\n', i); src = src[:i] + f"W={S!r}" + src[j:]
orb = types.ModuleType('orb'); sys.modules['orb'] = orb; exec(compile(src, 'orb.py', 'exec'), orb.__dict__)
_o = orb.obs
def obs(m, site):
    if site.startswith('tess') and site != 'tess': return m + 2457000, orb.known.tess(int(site[4:]))(m)
    return _o(m, site)
orb.obs = obs
if __name__ == '__main__':
    from orb import *
    if not os.path.exists('post0.npy'): exec(compile(open(S + 'post.py').read(), 'post.py', 'exec'), {'__name__': 'post'})
    J = json.load(open(net.LEAD + 'results/followup/s2peak_orbit.json'))['positions']
    D = [(t, r, d, 8., 'tess') for t, r, d, _, _ in TR] + [(58367.3, 353.2587, -17.7491, 3 / 3**.5, 'geo')]
    for s in (43, 44): D += [(t, r, d, 8., f'tess{s}') for t, r, d in J[f's{s}']]
    q = np.load('post0.npy')
    for name, D_ in (('j44', D), ('j21', D + [tuple(v) for v in J['ztf2021']])):
        ep = [orb.obs(d[0], d[4]) for d in D_]; P = q[np.random.default_rng(0).choice(len(q), 400, replace=False)]; c = (res(P, D_, ep, 8.)**2).sum(0); best = None
        for i in np.argsort(c)[:4]:
            r = fit(D_, P[i], it=40, h=4.)
            if best is None or r[4] < best[4]: best = r
        x, Cv, a, b, c2 = best; f = x + np.random.default_rng(0).multivariate_normal(np.zeros(6), Cv / np.outer(SC, SC), 1500) * SC; np.save(name + '.npy', f); np.save(name + '_x.npy', x); print(name, 'chi2 %.1f for %d numbers' % (c2, 2 * len(D_)), show(f), flush=True)
        for m, lab in ((59501.2, '2021-10-14'), (59105., '2020-09-13')):
            s = sky(f[:300], [orb.obs(m, 'ztf')], 4.)[0]; e = np.c_[(s[0] - np.median(s[0])) * np.cos(np.radians(s[1])), s[1] - np.median(s[1])] * 3600; print('  ', lab, 'RA %.5f Dec %.5f' % tuple(sky(x[None], [orb.obs(m, 'ztf')], 4.)[0][:, 0]), '1 sigma axes', np.sqrt(np.linalg.eigvalsh(np.cov(e.T))).round(2), flush=True)
