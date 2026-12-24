"""Refit the 11 final DECam positions of peak 3; save state and covariance; compare; places per year."""
import sys, json, numpy as np, math
sys.path.insert(0, '/home/user/tess-moving-objects/tools/archive')
import eph, fit
from astropy.time import Time
R = eph.ROOT; d = json.load(open(R + '/results/followup/peak3_final.json')); o = d['orbit']
obs = [dict(jd=q['mjd_mid_utc'] + 2400000.5, ra=q['ra_deg'], dec=q['dec_deg'], se=q['sigma_ra_cosdec_arcsec'], sn=q['sigma_dec_arcsec'], site='W84', tag=q['image']) for q in d['observations']]
t0 = o['epoch_jd_tdb']; S0 = o['barycentric_icrf_state_au_auday']
S, C, chi, res = fit.fit(S0, t0, obs); el = eph.elements(S, t0)
print('chi2', chi); print(np.c_[res]); print('dstate', S - np.array(S0)); print({k: (round(v, 6), round(o['elements_heliocentric'].get(k, np.nan), 6)) for k, v in el.items()})
json.dump(dict(name='peak3', state=list(S), cov=C.tolist(), epoch=t0, chi2=chi, n_obs=11, elements_heliocentric=el, note='refit of the 11 final DECam positions with tools/archive/fit.py'), open(R + '/results/archive/peak3_orbit.json', 'w'), indent=1)
P = fit.draw(S, C, 400); f = eph.integrate(P, t0, 2451544.5, 2461500)
rows = []
for y in range(2000, 2027):
    for mo, dd in ((2, 15), (4, 1), (5, 15), (7, 1)):
        j = Time(f'{y}-{mo:02d}-{dd:02d}T00:00:00', scale='utc').jd; ra, de, D, r = eph.sky(f, [j], '568', True); r0, d0, c = eph.cov(ra[:, 0], de[:, 0]); w, U = np.linalg.eigh(c)
        rows.append(f'{y}-{mo:02d}-{dd:02d} {ra[0,0]:.5f} {de[0,0]:+.5f} {math.sqrt(c[0,0]):.3f} {math.sqrt(c[1,1]):.3f} {math.sqrt(w[1]):.3f} {D[0,0]:.3f} {r[0,0]:.3f}')
open(R + '/results/archive/peak3/places.txt', 'w').write('date(0h UTC) RA Dec sE" sN" major" Delta r (Mauna Kea)\n' + '\n'.join(rows) + '\n')
print('\n'.join(rows[::4]))
