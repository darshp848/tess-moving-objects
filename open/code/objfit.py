"""Final orbit of a signal seen again, from open/positions.json (TESS as an extra line). objfit.py NAME NO ... ; prints a text block and writes OPEN_WORK/orbit_NAME.json"""
import sys, os, json, numpy as np, cloud, orbfit
from search import orbit, known
from scipy.stats import chi2
W = os.environ['OPEN_WORK']
for a in range(1, len(sys.argv), 2):
    name, no = sys.argv[a:a+2]; P = json.load(open(f'{W}/final_{name}.json')); from astropy.time import Time
    P.sort(key=lambda p: p['utc_mid']); O = [(Time(p['utc_mid'].rstrip('Z')).mjd, p['ra_deg'], p['dec_deg'], max(p['rms_ra'], p['rms_dec']), 'decam') for p in P]; C = cloud.Cloud(no, n=4000, span=80); f = orbfit.fit(C, O); g = orbfit.fit(C, O, f['p'], tess=0); X, V = C.m.state(orbfit.draws(f, 800)); E = orbit.elements(X, V); S = orbit.pack(C.fr, f['p'][None], np.zeros(1)); dof = 2 * len(O) - 6
    print(f"== {name} {no}: with TESS chi2 {f['chi']:.1f}; ground alone chi2 {g['chi_ground']:.1f} for {2*len(O)} numbers, 6 free, chance {chi2.sf(g['chi_ground'], dof):.3f}"); q = {k: (round(float(E[k][0]), 4), round(float(E[k].std()), 4)) for k in ('a', 'e', 'i', 'q', 'node', 'peri', 'r')}; print('  ', q, 'epoch JD TDB %.6f' % S['jd'][0], 'bary ICRF', [float('%.10g' % v) for v in S['bary'][0]])
    aJ = 5.2026; print('   Tisserand value (Jupiter) %.2f' % (aJ / E['a'][0] + 2 * np.cos(np.radians(E['i'][0])) * np.sqrt(E['a'][0] / aJ * (1 - E['e'][0]**2))))
    for p, r in zip(P, g['res']): print('     ', p['utc_mid'][:19], p['band'], p['sn'], p['mag'], 'residual', r, 'err', p['rms_ra'], 'width', p['width_ratio'], 'gaia', p['n_gaia'])
    N = sorted({p['utc_mid'][:10] for p in P}); L = []
    for n in N:
        k = [i for i, p in enumerate(P) if p['utc_mid'][:10] != n]; h = orbfit.fit(C, [O[i] for i in k], f['p']); m = [i for i in range(len(P)) if i not in k][0]; w = orbfit.where(h, [O[m][0]], ['decam'])[0]; d = ((O[m][1] - w[0]) * np.cos(np.radians(w[1])) * 3600, (O[m][2] - w[1]) * 3600); L.append((n, round(d[0], 2), round(d[1], 2), round(w[2], 2), round(w[3], 2)))
    print('   night left out (measured minus predicted E N; 1 sigma):', L); json.dump(dict(name=name, signal=no, elements={k: dict(value=v[0], sigma=v[1]) for k, v in q.items()}, frame='heliocentric, ecliptic J2000', epoch_jd_tdb=float(S['jd'][0]), bary_icrf_state_au_auday=S['bary'][0].tolist(), chi2_ground=g['chi_ground'], numbers=2 * len(O), chi2_with_tess=f['chi'], left_out=L, residuals=[[p['image'], *r] for p, r in zip(P, g['res'])]), open(f'{W}/orbit_{name}.json', 'w'), indent=1)
