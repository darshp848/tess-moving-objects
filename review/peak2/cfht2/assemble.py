"""Build my_positions.json from meas.json (joint fixed-width Gaussian fit, the adopted position) and psffit.json (empirical-PSF fit,
used only as an error term: |PSF fit - Gaussian fit| per axis is added in quadrature)."""
import json, hashlib, time, numpy as np
import cfmeas as c
M = json.load(open(c.OUT + 'meas.json')); P = {p['obs']: p for p in json.load(open(c.OUT + 'psffit.json'))}; rows = []
for m in M:
    if not m.get('found'): rows.append(dict(obs=m['obs'], band=m['band'], found=False, why=m.get('why'), mid_mjd_utc=m['mid_mjd_utc'])); continue
    p = P.get(m['obs']); est = [abs(x) for x in p['psf_minus_gauss_arcsec']] if p else [0.0, 0.0]
    cen, tie = m['err_centroid_arcsec'], m['err_tie_arcsec']
    rows.append(dict(obs=m['obs'], chip=m['chip'], band=m['band'], found=True, blended=m['blended'], how_found=m['how'],
        neighbours=m['neighbours'], mid_mjd_utc=m['mid_mjd_utc'], mjd_start=m['mjd_start'], exptime_s=m['exptime_s'], time_keywords=m['time_keywords'], mjdobs_minus_dateobs_utcobs_s=m['mjdobs_minus_dateobs_utcobs_s'],
        ra_deg=m['ra_deg'], dec_deg=m['dec_deg'],
        err_ra_cosdec_arcsec=float(np.sqrt(cen[0] ** 2 + tie[0] ** 2 + est[0] ** 2)), err_dec_arcsec=float(np.sqrt(cen[1] ** 2 + tie[1] ** 2 + est[1] ** 2)),
        err_centroid_arcsec=cen, err_tie_arcsec=tie, err_estimator_arcsec=est, err_colour_arcsec=m['err_colour_arcsec'], colour_slope_arcsec_per_mag=m['colour_slope_arcsec_per_mag'], cubic_minus_quadratic_arcsec=m['cubic_minus_quadratic_arcsec'],
        sn=m['sn'], sn_psf_fit=p['sn'] if p else None, fwhm_arcsec=m['fwhm_arcsec'], airmass=m['airmass'], tie_n_stars=m['tie']['2']['n'], tie_rms_arcsec=m['tie']['2']['rms'], tie_radius_arcmin=m['tie_radius_arcmin'],
        hdr_wcs_offset_arcsec=m['hdr_wcs_offset_arcsec'], pixel_xy_0based=[m['x'], m['y']], edge_px=m['edge_px'], single_fit_minus_joint_arcsec=m['single_fit_minus_joint_arcsec'],
        psf_fit_minus_gaussian_arcsec=p['psf_minus_gauss_arcsec'] if p else None, offset_from_rounded_place_arcsec=m['offset_from_rounded_place_arcsec'],
        same_place_elsewhere=[dict(obs=x['obs'], dt_min=x['dt_min'], forced_sn=x['forced_sn']) for x in m.get('same_place_elsewhere', [])], absent_elsewhere=m.get('absent'),
        peaks_within_4p5_arcsec=m['peaks_within_4p5_arcsec']))
doc = dict(what='Session R, second and separate measurement of peak 2 in single CFHT MegaPrime p images. Written before reading anything in review/peak2/cfht/ other than the exposure list and rounded places of predictions.json.',
           frame='ICRS (Gaia DR3 moved to the date); astrometric place at mid-exposure seen from CFHT', errors='1 sigma per axis, RA on the sky; centroid, tie (formal + cubic-quadratic + colour) and estimator difference in quadrature',
           position='joint fit of fixed-width Gaussians (object and fixed stars within 3.5 arcsec); quadratic tie to Gaia DR3 stars within 5 arcmin', exposures=rows)
json.dump(doc, open(c.HERE + 'my_positions.json', 'w'), indent=1)
R = [r for r in rows if r['found']]
for r in R: print('%sp %s %s mid MJD %.6f  %.6f %+.6f  err %.3f %.3f (cen %.3f %.3f tie %.3f %.3f est %.3f %.3f)  S/N %.1f  n %d  %s' % (r['obs'], r['chip'], r['band'], r['mid_mjd_utc'], r['ra_deg'], r['dec_deg'], r['err_ra_cosdec_arcsec'], r['err_dec_arcsec'], *r['err_centroid_arcsec'], *r['err_tie_arcsec'], *r['err_estimator_arcsec'], r['sn'], r['tie_n_stars'], 'BLENDED %s' % [(round(n['sep_arcsec'], 2), round(n['amp_ratio_star_over_object'], 1)) for n in r['neighbours']] if r['blended'] else ''))
# motion per night
nights = {}
for r in R: nights.setdefault(int(r['mid_mjd_utc'] + 0.2), []).append(r)
mot = []
for n, L in nights.items():
    a, b = L[0], L[-1]; dt = (b['mid_mjd_utc'] - a['mid_mjd_utc']) * 24; cd = np.cos(np.radians(a['dec_deg']))
    da = (b['ra_deg'] - a['ra_deg']) * cd * 3600; dd = (b['dec_deg'] - a['dec_deg']) * 3600; ea = np.hypot(a['err_ra_cosdec_arcsec'], b['err_ra_cosdec_arcsec']); ed = np.hypot(a['err_dec_arcsec'], b['err_dec_arcsec'])
    mot.append(dict(night_mjd=n, first=a['obs'], last=b['obs'], hours=dt, dra_arcsec=float(da), ddec_arcsec=float(dd), err=[float(ea), float(ed)], rate_arcsec_per_hour=[float(da / dt), float(dd / dt)]))
    print('night MJD %d  %s -> %s  %.3f h  moved %+.3f +- %.3f (RA), %+.3f +- %.3f (Dec) arcsec = %+.2f, %+.2f arcsec/h' % (n, a['obs'], b['obs'], dt, da, ea, dd, ed, da / dt, dd / dt))
json.dump(mot, open(c.HERE + 'motion.json', 'w'), indent=1)
