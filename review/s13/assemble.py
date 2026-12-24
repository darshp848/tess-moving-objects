"""Build my_positions.json (and stamps.png) from the per-image measurement files. Adapted from review/peak3/assemble.py."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch
OUT = '/home/user/work-r/s13/out/'; HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
OBJ_BPRP, OBJ_BPRP_ERR = 1.25, 0.30   # assumed Gaia BP-RP of the object (not measured)
EDGE_EXTRA = 0.30                     # arcsec per axis, rules.txt addendum, for the image measured inside flagged edge columns
emp = json.load(open(OUT + 'empty_check.json')) if os.path.exists(OUT + 'empty_check.json') else {}
phot = json.load(open(OUT + 'phot.json')) if os.path.exists(OUT + 'phot.json') else {}
rows = []
for t in fetch.IMAGES:
    m = json.load(open(OUT + f'meas_{t[0]}_{t[3]}.json'))
    if not m.get('found'):
        rows.append(dict(object=t[0], exposure=m['exposure'], expnum=m['expnum'], ccd=m['ccd'], filter=m['filter'], found=False, why=m.get('why'), mid_utc=m['mid_utc'])); continue
    T = m['ties']; b = T['B6']; c = np.cos(np.radians(b['dec'])); f = m['fit']; inj = m['injection']
    J = np.array(m['pix_to_sky'])
    ex = max(f['ex'], inj['sx']) if inj else f['ex']; ey = max(f['ey'], inj['sy']) if inj else f['ey']
    cov = J @ np.diag([ex ** 2, ey ** 2]) @ J.T; cen = np.sqrt(np.diag(cov))
    alt = ['Ball_quad', 'A4', 'Aall_quad']
    dra = np.array([(T[k]['ra'] - b['ra']) * c * 3600 for k in alt]); dde = np.array([(T[k]['dec'] - b['dec']) * 3600 for k in alt])
    sys_ra, sys_de = float(np.sqrt((dra ** 2).mean())), float(np.sqrt((dde ** 2).mean()))
    sl = T['Ball']['colour_slope_xi_eta_arcsec_per_mag']; dc = OBJ_BPRP - b['med_bp_rp']
    col_ra, col_de = sl[0] * dc, sl[1] * dc; ecol_ra, ecol_de = abs(sl[0]) * OBJ_BPRP_ERR, abs(sl[1]) * OBJ_BPRP_ERR
    tie_ra = float(np.sqrt(b['tie_err'] ** 2 + sys_ra ** 2 + ecol_ra ** 2 + col_ra ** 2)); tie_de = float(np.sqrt(b['tie_err'] ** 2 + sys_de ** 2 + ecol_de ** 2 + col_de ** 2))
    w = list(m['warnings']); edge_flag = m['edge_dist_px'] < 14
    if m['edge_dist_px'] < 130: w.append('object is %.0f px from the CCD edge' % m['edge_dist_px'])
    if m['header_wcscal'] != 'Successful': w.append('header WCS calibration: %s' % m['header_wcscal'])
    others = m['peaks_in_5arcsec'][1:]
    if others: w.append('other peak(s) inside the 2.5 arcsec search radius: ' + '; '.join('S/N %.1f at %.1f arcsec' % (p['sn_smoothed'], p['dist_arcsec']) for p in others))
    extra = EDGE_EXTRA if edge_flag else 0.0
    ph = m['phot'] if m['phot'].get('mag') else phot.get(f"{t[0]}_{t[3]}", m['phot']); e = emp.get(f"{t[0]}_{m['date_obs'][:10]}", {})
    rows.append(dict(
        object=t[0], exposure=m['exposure'], expnum=m['expnum'], ccd=m['ccd'], filter=m['filter'], viewer_layer=m['layer'], found=True,
        mid_utc=m['mid_utc'], mid_mjd_utc=m['mid_mjd_utc'], exptime_s=m['exptime_s'], header_date_obs=m['date_obs'], header_openshut=m['openshut'], time_source=m['time_source'],
        ra_deg=b['ra'], dec_deg=b['dec'],
        err_ra_cosdec_arcsec=float(np.sqrt(cen[0] ** 2 + tie_ra ** 2 + extra ** 2)), err_dec_arcsec=float(np.sqrt(cen[1] ** 2 + tie_de ** 2 + extra ** 2)),
        err_centroid_ra_arcsec=float(cen[0]), err_centroid_dec_arcsec=float(cen[1]), err_tie_ra_arcsec=tie_ra, err_tie_dec_arcsec=tie_de, err_edge_extra_arcsec=extra,
        in_flagged_edge_columns=bool(edge_flag),
        err_parts=dict(centroid_px_fit=[f['ex'], f['ey']], centroid_px_injections=[inj['sx'], inj['sy']] if inj else None, n_injections=inj['n'] if inj else 0,
                       tie_formal_arcsec=b['tie_err'], tie_model_spread_arcsec=[sys_ra, sys_de], colour_shift_not_applied_arcsec=[col_ra, col_de], assumed_object_bprp=OBJ_BPRP),
        sn=m['sn'], sn_note='amplitude over its error in a fixed-width Gaussian fit', smoothed_peak_sn=m['peaks_in_5arcsec'][0]['sn_smoothed'],
        n_tie_stars=b['n'], tie_rms_ra_arcsec=b['rms_xi'], tie_rms_dec_arcsec=b['rms_eta'], gaia_source=m.get('gaia_source'), n_gaia_stars_on_ccd=m['n_gaia_matched'],
        alt_ties_minus_adopted_arcsec={k: [float((T[k]['ra'] - b['ra']) * c * 3600), float((T[k]['dec'] - b['dec']) * 3600)] for k in T if k != 'B6'},
        pixel_xy_0based=[f['x'], f['y']], edge_dist_px=m['edge_dist_px'], psf_fwhm_arcsec=m['psf_fwhm_arcsec'], airmass=m['airmass'],
        mag=ph.get('mag'), mag_err=ph.get('mag_err'), mag_tied_to=ph.get('tied_to', ph.get('error')),
        rounded_place_deg=m['pred_radec'], offset_from_rounded_place_arcsec=[float((b['ra'] - m['pred_radec'][0]) * c * 3600), float((b['dec'] - m['pred_radec'][1]) * 3600)],
        same_place_other_nights=e.get('checked', []), warnings=w))
doc = dict(what='Reviewer (session R) blind measurement of the Sector 13 camera 1 CCD 3 peaks p1 (868.5, 1928.2) and p2 (994.7, 1995.3) in DECam CCD images. Search centres: places rounded to 2 arcsec (rules.txt). Written before reading the measured positions of sessions G and E.',
           frame='ICRS, Gaia DR3 reference frame; astrometric place at mid-exposure as seen from the telescope', errors='1 sigma per axis; RA errors are on the sky (RA*cos Dec)',
           not_reached=['p1 c4d_190808_010736 i: not in the ls-dr10 or ls-dr11 exposure list of the Legacy Surveys viewer at the rounded place'], images=rows)
json.dump(doc, open(HERE + 'my_positions.json', 'w'), indent=1)
for r in rows:
    if not r['found']: print(r['object'], r['exposure'], 'NOT FOUND', r['why']); continue
    print('%s %-18s %-3s %s %s  %.6f %+.6f  err %.3f %.3f (cen %.3f %.3f tie %.3f %.3f) S/N %4.1f n %3d mag %s  off %+.2f %+.2f %s' % (
        r['object'], r['exposure'], r['ccd'], r['filter'], r['mid_utc'], r['ra_deg'], r['dec_deg'], r['err_ra_cosdec_arcsec'], r['err_dec_arcsec'], r['err_centroid_ra_arcsec'], r['err_centroid_dec_arcsec'],
        r['err_tie_ra_arcsec'], r['err_tie_dec_arcsec'], r['sn'], r['n_tie_stars'], ('%.2f+-%.2f' % (r['mag'], r['mag_err'])) if r['mag'] else 'none', *r['offset_from_rounded_place_arcsec'], 'EDGE' if r['in_flagged_edge_columns'] else ''))
if '--stamps' in sys.argv:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    R = [r for r in rows if r['found']]; fig, ax = plt.subplots(2, 7, figsize=(16, 5.2))
    for a in ax.flat: a.axis('off')
    for a, r in zip(ax.flat, R):
        z = np.load(OUT + f'stamp_{r["object"]}_{r["expnum"]}.npz'); st = z['st']; x0, y0 = int(z['x0']), int(z['y0']); fx, fy = float(z['fx']), float(z['fy'])
        h = 28; cx, cy = int(round(fx)) - x0, int(round(fy)) - y0
        s = st[max(0, cy - h):cy + h + 1, max(0, cx - h):cx + h + 1]; sd = 1.48 * np.median(abs(s - np.median(s)))
        a.imshow(s, origin='lower', cmap='gray_r', vmin=-2 * sd, vmax=6 * sd, extent=[max(0, cx - h) + x0 - .5, max(0, cx - h) + x0 - .5 + s.shape[1], max(0, cy - h) + y0 - .5, max(0, cy - h) + y0 - .5 + s.shape[0]])
        a.plot([float(z['px'])], [float(z['py'])], '+', color='tab:blue', ms=14, mew=1); a.add_patch(plt.Circle((fx, fy), 6, fill=False, color='tab:red', lw=0.8))
        a.set_title('%s %s %s %s\nS/N %.0f' % (r['object'], r['header_date_obs'][:10], r['filter'], r['ccd'], r['sn']), fontsize=8)
    fig.text(0.5, 0.01, 'CCD pixels, 15 arcsec across. Blue +: rounded place (rules.txt). Red circle: my centroid.', ha='center', fontsize=9)
    plt.tight_layout(); plt.savefig(HERE + 'stamps.png', dpi=70)
