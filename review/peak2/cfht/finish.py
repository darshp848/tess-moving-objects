"""Build my_positions.json from the CFHT measurements, then the orbit fits:
 A: ZTF prior (orbit_fit2_full.json) + 7 MPC positions + my CFHT positions;  B: my CFHT positions + 7 MPC positions, no ZTF."""
import sys, os, json, glob, numpy as np
from scipy.stats import chi2 as CH2
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import p2orbit as PO, orbit
OUT = '/home/user/work-r/peak2cfht/out/'
R = {os.path.basename(f)[5:12]: json.load(open(f)) for f in sorted(glob.glob(OUT + 'cfht_1*.json'))}
F = {os.path.basename(f)[7:14]: json.load(open(f)) for f in sorted(glob.glob(OUT + 'forced_1*.json'))}
import cfht_forced as CF
rows = []; skipped = []
for o, r in sorted(R.items()):
    if r['edge_dist_px'] < 20: skipped.append(dict(obs=o, filter=r['filter'], mid_utc=r['mid_utc'], result='predicted place is %.0f px (%.0f arcsec) outside the chip %s; no decision' % (-r['edge_dist_px'], -r['edge_dist_px'] * 0.186, r['extname']))); continue
    s = CF.pick(r); d = F.get(o, {}).get('deblend'); base = dict(exposure=o + 'p', chip=r['extname'], filter=r['filter'], mid_utc=r['mid_utc'], mid_mjd_utc=r['mid_mjd_utc'], exptime_s=r['exptime_s'], time_source=r['time_source'], header_mjd_obs=r['mjd_obs_start'],
                                                                  psf_fwhm_arcsec=r['psf_fwhm_arcsec'], n_gaia_stars_on_chip=r['n_gaia_stars'], header_wcs_offset_px=r['header_wcs_offset_px'], gaia_source=r['gaia_source'], pred_radec=r['pred_radec'],
                                                                  same_place_other_exposures=[dict(place_of=f['place_from'], dt_days=f['dt_days'], forced_sn=f['forced_sn']) for f in F.get(o, {}).get('forced', [])])
    n_in = sum(1 for q in r['sources'] if 'sn' in q and abs(q['along']) <= 7.5 and abs(q['across']) <= 3.0 and q['sn'] >= 5)
    if d and (s is None or o in ('1038342', '1038343', '1118978', '1118979')):
        extra = 0.10 if o.startswith('1118') else 0.05
        cen = d['err_centroid']; tie = float(np.hypot(d['tie_err'], 0.01)); w = ['two-source fit: the object is %.2f arcsec from a star %.1f times as bright; start value of the fit = offset seen in the other exposures; %.2f arcsec added to the error' % (d['sep_arcsec'], d['star_amp'] / d['amp'], extra)]
        rows.append(dict(base, method='two fixed-width Gaussians fitted together', ra_deg=d['ra'], dec_deg=d['dec'], err_ra_cosdec_arcsec=float(np.sqrt(cen[0] ** 2 + tie ** 2 + extra ** 2)), err_dec_arcsec=float(np.sqrt(cen[1] ** 2 + tie ** 2 + extra ** 2)),
                         err_centroid_arcsec=cen, err_tie_arcsec=[tie, tie], sn=d['sn'], n_tie_stars=d['tie_n'], tie_rms_arcsec=d['tie_rms'], offset_from_prediction_EN_arcsec=d['offset_EN'], mag=None, single_source_fit=(s and dict(offset_EN=s['offset_EN'], sn=s['sn'])),
                         n_sources_sn5_in_region=n_in, warnings=w))
    elif s:
        rows.append(dict(base, method='one fixed-width Gaussian', ra_deg=s['ra'], dec_deg=s['dec'], err_ra_cosdec_arcsec=s['err'][0], err_dec_arcsec=s['err'][1], err_centroid_arcsec=s['err_centroid'], err_tie_arcsec=s['err_tie'], sn=s['sn'],
                         n_tie_stars=s['tie_n'], tie_rms_arcsec=s['tie_rms'], tie_model=s['tie_model'], alt_ties_minus_adopted_arcsec=s['alt_ties'], offset_from_prediction_EN_arcsec=s['offset_EN'], width_ratio=s['width_ratio'],
                         mag=s['mag_elixir_gaussian'], mag_note='Elixir header zero point (PHOT_C + PHOT_K (airmass-1)) with a Gaussian flux: rough, likely 0.1-0.3 mag too faint', gaia_within_1p5_arcsec=s['gaia_within_1p5'],
                         n_sources_sn5_in_region=n_in, warnings=[]))
    else: skipped.append(dict(obs=o, filter=r['filter'], mid_utc=r['mid_utc'], result='no candidate'))
doc = dict(what='Reviewer (session R, measurer) positions of peak 2 in CFHT MegaPrime images (CADC, processed p files). Rules written before any pixel.',
           frame='ICRS, Gaia DR3 stars moved to the image date; astrometric place at mid-exposure seen from CFHT (568)', errors='1 sigma per axis, RA on the sky', images=rows, not_measured=skipped)
json.dump(doc, open(HERE + 'my_positions.json', 'w'), indent=1)
for r in rows: print('%s %s %s %s  %.6f %+.6f  err %.3f %.3f  S/N %5.1f  n %3d  off %+.2f %+.2f  %s' % (r['exposure'], r['chip'], r['filter'], r['mid_utc'], r['ra_deg'], r['dec_deg'], r['err_ra_cosdec_arcsec'], r['err_dec_arcsec'], r['sn'], r['n_tie_stars'], *r['offset_from_prediction_EN_arcsec'], r['method'][:3]))
if '--orbit' in sys.argv:
    t = np.array([Time(r['mid_utc'], scale='utc').jd for r in rows]); ra = np.array([r['ra_deg'] for r in rows]); de = np.array([r['dec_deg'] for r in rows]); ea = np.array([r['err_ra_cosdec_arcsec'] for r in rows]); ed = np.array([r['err_dec_arcsec'] for r in rows])
    extra = (t, ra, de, ['568'] * len(t), ea, ed)
    A0 = PO.combine(); A = PO.combine(extra=extra)
    n = len(t); a, b = A['resid']; print('\nA: ZTF prior + 7 MPC + %d CFHT: chi2 prior %.2f (6) + positions %.2f (%d numbers); total %.2f for %d dof, p %.3f' % (n, A['chi2_prior'], A['chi2_obs'], A['n_obs'], A['chi2_prior'] + A['chi2_obs'], A['n_obs'], CH2.sf(A['chi2_prior'] + A['chi2_obs'], A['n_obs'])))
    lab = ['MPC ' + s for s in A['st'][:7]] + [r['exposure'] for r in rows]; resA = []
    for i in range(len(a)): print('   %-10s dRA %+.3f (%+.2f sig) dDec %+.3f (%+.2f sig)' % (lab[i], a[i], a[i] / A['era'][i], b[i], b[i] / A['ede'][i])); resA.append(dict(obs=lab[i], dra=float(a[i]), ddec=float(b[i]), sig=[float(a[i] / A['era'][i]), float(b[i] / A['ede'][i])]))
    # B: no ZTF prior. Start from A, free fit of CFHT + MPC.
    tm, rm, dm, sm = PO.mpc(); T = np.r_[tm, t]; RA = np.r_[rm, ra]; DE = np.r_[dm, de]; ST = sm + ['568'] * n; EA = np.r_[np.full(7, 0.3), ea]; ED = np.r_[np.full(7, 0.3), ed]
    sc = np.array([1e-4] * 3 + [1e-8] * 3); x0 = A['x'].copy(); t0 = A['t0']
    def f(p):
        u, v = PO.resid_sky(x0 + p * sc, t0, T, RA, DE, ST); return np.r_[u / EA, v / ED]
    p = np.zeros(6)
    for _ in range(8):
        r_ = f(p); J = np.zeros((len(r_), 6)); h = 0.05
        for i in range(6): dp = np.zeros(6); dp[i] = h; J[:, i] = (f(p + dp) - f(p - dp)) / (2 * h)
        st = np.linalg.lstsq(J, -r_, rcond=1e-14)[0]; p = p + st
        if abs(st).max() < 1e-4: break
    r_ = f(p); xB = x0 + p * sc; CB = np.linalg.inv(J.T @ J) * np.outer(sc, sc); chiB = float((r_ ** 2).sum()); dofB = len(r_) - 6
    print('\nB: 7 MPC + %d CFHT, no ZTF: chi2 %.2f for %d dof, p %.3f' % (n, chiB, dofB, CH2.sf(chiB, dofB)))
    uB, vB = PO.resid_sky(xB, t0, T, RA, DE, ST); resB = []
    for i in range(len(uB)): print('   %-10s dRA %+.3f (%+.2f sig) dDec %+.3f (%+.2f sig)' % (lab[i], uB[i], uB[i] / EA[i], vB[i], vB[i] / ED[i])); resB.append(dict(obs=lab[i], dra=float(uB[i]), ddec=float(vB[i])))
    xz, tz, Cz = PO.load_prior(); dz = xB - xz; c2 = float(dz @ np.linalg.solve(Cz + CB, dz)); print('B minus the frozen ZTF orbit, in the two covariances: chi2 %.2f for 6 (p %.3f)' % (c2, CH2.sf(c2, 6)))
    sys.path.insert(0, HERE)
    def elements(x):
        mu = orbit.K2 * sum(orbit.BOD.values()); eps = np.radians(23.4392911); Rm = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]]); r = Rm @ x[:3]; v = Rm @ x[3:]; rn = np.linalg.norm(r); hh = np.cross(r, v); e = np.cross(v, hh) / mu - r / rn; en = np.linalg.norm(e); a_ = 1 / (2 / rn - v @ v / mu)
        return dict(a=float(a_), e=float(en), i=float(np.degrees(np.arccos(hh[2] / np.linalg.norm(hh)))), q=float(a_ * (1 - en)), node=float(np.degrees(np.arctan2(hh[0], -hh[1])) % 360), r=float(rn))
    def el_sig(x, C):
        w, V = np.linalg.eigh(C); S = V * np.sqrt(np.clip(w, 0, None)); e0 = elements(x); J = np.array([[(elements(x + S[:, i])[k] - elements(x - S[:, i])[k]) / 2 for i in range(6)] for k in e0]); return {k: float(np.sqrt((J[j] ** 2).sum())) for j, k in enumerate(e0)}
    print('\nelements (barycentric, ecliptic J2000, epoch JD %.2f TDB) and formal 1-sigma:' % t0)
    tab = {}
    for name, x, C in (('ZTF frozen (prior)', xz, Cz), ('ZTF + MPC', A0['x'], A0['C']), ('A: ZTF + MPC + CFHT', A['x'], A['C']), ('B: MPC + CFHT only', xB, CB)):
        e = elements(x); s = el_sig(x, C); tab[name] = dict(elements=e, sigma=s, state=x.tolist()); print('   %-22s' % name, ' '.join('%s %.5f +- %.5f' % (k, e[k], s[k]) for k in ('a', 'e', 'i', 'q', 'node', 'r')))
    print('\npredicted place error (formal 1-sigma, long and short axis, arcsec) seen from CFHT:'); pe = {}
    for iso in ('2008-10-26T07:00:00', '2009-09-21T09:00:00', '2019-11-01T10:00:00', '2026-12-24T12:00:00', '2027-12-01T10:00:00', '2030-12-01T10:00:00', '2036-12-01T10:00:00'):
        tj = Time(iso, scale='utc').jd; line = []; pe[iso] = {}
        for name, x, C in (('ZTF', xz, Cz), ('ZTF+MPC', A0['x'], A0['C']), ('A', A['x'], A['C']), ('B', xB, CB)):
            pa, pd, _, P = PO.sky_cov(x, t0, C, tj, '568'); w = np.sqrt(np.clip(np.linalg.eigvalsh(P), 0, None)); line.append('%s %.2f x %.2f' % (name, w[1], w[0])); pe[iso][name] = [float(w[1]), float(w[0]), pa, pd]
        print('   %s: ' % iso[:10] + ';  '.join(line))
    json.dump(dict(epoch_jd_tdb=t0, A=dict(state=A['x'].tolist(), cov=A['C'].tolist(), chi2_prior=A['chi2_prior'], chi2_positions=A['chi2_obs'], n_numbers=A['n_obs'], residuals=resA),
                   B=dict(state=xB.tolist(), cov=CB.tolist(), chi2=chiB, dof=dofB, residuals=resB, chi2_vs_ztf_orbit=c2), elements=tab, prediction_errors=pe,
                   model='Sun + 8 planets (DE440s), DOP853; topocentric (568, G37, V00 from geodetic coordinates), light time iterated'), open(HERE + 'my_orbit.json', 'w'), indent=1)
