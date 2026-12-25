"""Final orbit of C28: S35 and S8 tracks (TESS) and three DECam places; writes OPEN_WORK/orbit_A36.json in the form of objfit.py"""
import json, os, numpy as np, orbfit; from astropy.time import Time
from c28 import C, s8
from search import orbit
W = os.environ['OPEN_WORK']; P = sorted(json.load(open(W + '/final_A36.json')), key=lambda p: p['utc_mid']); O = [(Time(p['utc_mid'].rstrip('Z')).mjd, p['ra_deg'], p['dec_deg'], .4, 'decam') for p in P]; f = orbfit.fit(C, s8 + O); D = orbfit.draws(f, 800); E = orbit.elements(*C.m.state(D)); S = orbit.pack(C.fr, f['p'][None], np.zeros(1)); q = {k: (round(float(E[k][0]), 4), round(float(E[k].std()), 4)) for k in ('a', 'e', 'i', 'q', 'node', 'peri', 'r')}; print('chi2 %.1f p %.3f' % (f['chi'], f['prob']), q, f['res'], 'JD', S['jd'][0])
L = []
for n in range(len(O)): h = orbfit.fit(C, s8 + O[:n] + O[n+1:], f['p']); w = orbfit.where(h, [O[n][0]], ['decam'])[0]; L.append((P[n]['utc_mid'][:10], round((O[n][1] - w[0]) * np.cos(np.radians(w[1])) * 3600, 2), round((O[n][2] - w[1]) * 3600, 2), round(w[2], 1), round(w[3], 1)))
print(L); g = orbfit.fit(C, O, f['p'], tess=0); print('DECam alone', g['chi'], g['el'])
json.dump(dict(name='A36', signal='C28', elements={k: dict(value=v[0], sigma=v[1]) for k, v in q.items()}, frame='heliocentric, ecliptic J2000', epoch_jd_tdb=float(S['jd'][0]), bary_icrf_state_au_auday=S['bary'][0].tolist(), chi2_ground=f['chi_ground'], numbers=2 * (len(O) + 3) + 4, chi2_with_tess=f['chi'], left_out=L, residuals=[[p['image'], *r] for p, r in zip(P, f['res'][3:])]), open(W + '/orbit_A36.json', 'w'), indent=1)
