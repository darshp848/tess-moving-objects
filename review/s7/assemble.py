"""Build my_positions.json and stamps.png from the per-image measurement files."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch
OUT = '/home/user/work-r/s7/out/'; HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
OBJ_BPRP, OBJ_BPRP_ERR = 1.2, 0.4   # assumed Gaia BP-RP of the object (not measured: one r, two z, two i images)
emp = json.load(open(OUT + 'empty_check.json')) if os.path.exists(OUT + 'empty_check.json') else {}
rows = []
notfound = []
for t in fetch.IMAGES:
    if not os.path.exists(OUT + f'meas_{t[2]}.json'): notfound.append(dict(exposure=t[0], filter=t[1], expnum=t[2], ccd=t[3], result='not measured (image not served or fit failed)')); continue
    m = json.load(open(OUT + f'meas_{t[2]}.json'))
    if not m.get('found'):
        notfound.append(dict(exposure=m['exposure'], filter=m['filter'], expnum=m['expnum'], ccd=m['ccd'], mid_utc=m['mid_utc'], exptime_s=m['exptime_s'], psf_fwhm_arcsec=m['psf_fwhm_arcsec'], pred_xy=m['pred_xy'], result='no peak above 3.5 (smoothed map) within 2.5 arcsec', why=m.get('why'))); continue
    T = m['ties']; b = T['B6']; c = np.cos(np.radians(b['dec'])); f = m['fit']; inj = m['injection']
    J = np.array(m['pix_to_sky'])
    ex = max(f['ex'], inj['sx']) if inj else f['ex']; ey = max(f['ey'], inj['sy']) if inj else f['ey']
    cov = J @ np.diag([ex ** 2, ey ** 2]) @ J.T; cen = np.sqrt(np.diag(cov))
    alt = ['Ball_quad', 'A4', 'Aall_quad']
    dra = np.array([(T[k]['ra'] - b['ra']) * c * 3600 for k in alt]); dde = np.array([(T[k]['dec'] - b['dec']) * 3600 for k in alt])
    sys_ra, sys_de = float(np.sqrt((dra ** 2).mean())), float(np.sqrt((dde ** 2).mean()))
    # colour (atmospheric dispersion) term: residual slope from the all-CCD fit, evaluated at the assumed object colour
    sl = T['Ball']['colour_slope_xi_eta_arcsec_per_mag']; dc = OBJ_BPRP - b['med_bp_rp']
    col_ra, col_de = sl[0] * dc, sl[1] * dc
    ecol_ra, ecol_de = abs(sl[0]) * OBJ_BPRP_ERR, abs(sl[1]) * OBJ_BPRP_ERR
    tie_ra = float(np.sqrt(b['tie_err'] ** 2 + sys_ra ** 2 + ecol_ra ** 2 + col_ra ** 2)); tie_de = float(np.sqrt(b['tie_err'] ** 2 + sys_de ** 2 + ecol_de ** 2 + col_de ** 2))
    w = list(m['warnings'])
    if m['edge_dist_px'] < 130: w.append('object is %.0f px from the CCD edge; tie stars lie on one side only' % m['edge_dist_px'])
    if m['header_wcscal'] != 'Successful': w.append('header says the community-pipeline WCS calibration %s; my tie does not use its zero point, scale or rotation' % m['header_wcscal'])
    others = [p for p in m['peaks_in_search'][1:]]
    if others: w.append('other peak(s) inside the 2.5 arcsec search radius: ' + '; '.join('S/N %.1f at %.1f arcsec' % (p['sn_smoothed'], p['dist_arcsec']) for p in others))
    if m['layer'].startswith('/'): w.append('local single-chip file without a data-quality mask: only non-finite pixels were treated as bad')
    ph = m['phot']; e = emp.get(m['date_obs'][:10], {})
    rows.append(dict(
        exposure=m['exposure'], expnum=m['expnum'], ccd=m['ccd'], filter=m['filter'], source=('Legacy Surveys viewer layer ' + m['layer']) if not m['layer'].startswith('/') else ('local chip file ' + os.path.basename(m['layer'])),
        mid_utc=m['mid_utc'], mid_mjd_utc=m['mid_mjd_utc'], exptime_s=m['exptime_s'], header_date_obs=m['date_obs'], header_openshut=m['openshut'], time_source=m['time_source'],
        ra_deg=b['ra'], dec_deg=b['dec'],
        err_ra_cosdec_arcsec=float(np.hypot(cen[0], tie_ra)), err_dec_arcsec=float(np.hypot(cen[1], tie_de)),
        err_centroid_ra_arcsec=float(cen[0]), err_centroid_dec_arcsec=float(cen[1]), err_tie_ra_arcsec=tie_ra, err_tie_dec_arcsec=tie_de,
        err_parts=dict(centroid_px_fit=[f['ex'], f['ey']], centroid_px_injections=[inj['sx'], inj['sy']] if inj else None, n_injections=inj['n'] if inj else 0,
                       tie_formal_arcsec=b['tie_err'], tie_model_spread_arcsec=[sys_ra, sys_de],
                       colour_shift_not_applied_arcsec=[col_ra, col_de], colour_slope_arcsec_per_mag_bprp=sl, tie_star_median_bprp=b['med_bp_rp'], assumed_object_bprp=OBJ_BPRP),
        sn=m['sn'], sn_note='amplitude over its error in a fixed-width Gaussian fit',
        n_tie_stars=b['n'], tie_rms_ra_arcsec=b['rms_xi'], tie_rms_dec_arcsec=b['rms_eta'], tie_radius_arcmin=b['max_radius_arcmin'],
        tie_method='6-parameter linear fit to Gaia DR3 (moved to the image date with proper motion and parallax) of pixel positions passed through the header TPV distortion polynomial; stars within 6 arcmin; 3-sigma clipping',
        gaia_source=m.get('gaia_source'), n_gaia_stars_on_ccd=m['n_gaia_matched'],
        alt_ties_minus_adopted_arcsec={k: [float((T[k]['ra'] - b['ra']) * c * 3600), float((T[k]['dec'] - b['dec']) * 3600)] for k in T if k != 'B6'},
        pixel_xy_0based=[f['x'], f['y']], edge_dist_px=m['edge_dist_px'], psf_fwhm_arcsec=m['psf_fwhm_arcsec'], airmass=m['airmass'],
        mag=ph.get('mag'), mag_err=ph.get('mag_err'), mag_tied_to=ph.get('tied_to', ph.get('error')), zp_scatter=ph.get('zp_scatter'),
        width_ratio_object_to_stars=m.get('width_ratio'), masked_px_in_core=m.get('masked_px_in_core'), n_peaks_in_2p5arcsec=len(m['peaks_in_search']),
        offset_from_given_place_arcsec=[float((b['ra'] - m['pred_radec'][0]) * c * 3600), float((b['dec'] - m['pred_radec'][1]) * 3600)],
        same_place_other_nights=[dict(filter=o.get('filter'), date=o.get('date_obs', '')[:10], exptime=o.get('exptime'), forced_sn=o.get('forced_sn'),
                                      max_sn_within_1p5arcsec=o.get('max_smoothed_sn_within_1p5arcsec'), approx_5sigma_limit_mag=o.get('approx_5sigma_limit_mag')) for o in e.get('checked', [])],
        warnings=w))
doc = dict(what='Reviewer (session R) blind measurement of the S7 camera 1 CCD 4 slow peak (783.8, 1741.8) object in the DECam images the Legacy Surveys viewer serves. Written before reading any measurement of sessions A, F or the lead.',
           frame='ICRS, Gaia DR3 reference frame (Gaia-CRF3); astrometric place at mid-exposure as seen from the telescope',
           errors='1 sigma per axis; RA errors are on the sky (RA*cos Dec)', images=rows, not_found=notfound)
json.dump(doc, open(HERE + 'my_positions.json', 'w'), indent=1)
for r in rows:
    print('%-19s %-3s %s %s  %.6f %+.6f  err %.3f %.3f (cen %.3f %.3f tie %.3f %.3f) S/N %4.1f n %3d rms %.3f %.3f mag %s+-%s col %+.3f %+.3f  O-C %+.2f %+.2f' % (
        r['exposure'][:19], r['ccd'], r['filter'], r['mid_utc'], r['ra_deg'], r['dec_deg'], r['err_ra_cosdec_arcsec'], r['err_dec_arcsec'], r['err_centroid_ra_arcsec'], r['err_centroid_dec_arcsec'],
        r['err_tie_ra_arcsec'], r['err_tie_dec_arcsec'], r['sn'], r['n_tie_stars'], r['tie_rms_ra_arcsec'], r['tie_rms_dec_arcsec'], r['mag'], r['mag_err'], *r['err_parts']['colour_shift_not_applied_arcsec'], *r['offset_from_given_place_arcsec']))
# stamps
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 5, figsize=(13, 6))
for a, r in zip(ax.flat, rows):
    z = np.load(OUT + f'stamp_{r["expnum"]}.npz'); st = z['st']; x0, y0 = int(z['x0']), int(z['y0']); fx, fy = float(z['fx']), float(z['fy'])
    h = 28; cx, cy = int(round(fx)) - x0, int(round(fy)) - y0
    s = st[max(0, cy - h):cy + h + 1, max(0, cx - h):cx + h + 1]; sd = 1.48 * np.median(abs(s - np.median(s)))
    a.imshow(s, origin='lower', cmap='gray_r', vmin=-2 * sd, vmax=6 * sd, extent=[max(0, cx - h) + x0 - .5, cx + h + x0 + .5, max(0, cy - h) + y0 - .5, cy + h + y0 + .5])
    a.plot([float(z['px'])], [float(z['py'])], '+', color='tab:blue', ms=14, mew=1); a.add_patch(plt.Circle((fx, fy), 6, fill=False, color='tab:red', lw=0.8))
    a.set_title('%s %s %s  S/N %.0f' % (r['header_date_obs'][:10], r['filter'], r['ccd'], r['sn']), fontsize=9); a.set_xticks([]); a.set_yticks([])
[a.axis('off') for a in ax.flat[len(rows):]]
fig.suptitle('CCD pixels, 15 arcsec across. Blue +: given place. Red circle: my centroid.', fontsize=9)
plt.tight_layout(); plt.savefig(HERE + 'stamps.png', dpi=80)
