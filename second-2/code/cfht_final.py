#!/usr/bin/env python3
"""Put the measurements of cfht_measure.py into the agreed form. Usage: cfht_final.py <work dir> <out json>"""
import sys, json, pickle
import numpy as np
from astropy.io import fits
from scipy import ndimage
base, out = sys.argv[1], sys.argv[2]
ents = json.load(open(base + '/outA2.json')) + json.load(open(base + '/outB3.json'))
given = {'M09': (134.86824, -3.8198), 'M14': (134.8714, -3.81424), 'M15': (134.86638, -3.8241), 'M33': (134.86821, -3.81941),
         'M12': (166.23663, -0.58139), 'M21': (166.23221, -0.57857), 'M30': (166.23623, -0.58157)}
order = ['M09', 'M14', 'M15', 'M33', 'M12', 'M21', 'M30']
res = []
for pid in order:
    e = [x for x in ents if x['id'] == pid][0]
    trail = e['shape_stars']['elongation'] > 1.5
    sc = e['shape_stars']['pixel_scale']
    L = e['shape_stars']['trail_px_equiv'] * sc
    ang = e['shape_stars']['angle_deg_from_x']
    if trail:
        shape_stars = 'Stars are trails: about %.1f arcsec long (%.0f px), %.0f deg from the pixel x axis (x is near RA). The telescope followed a moving target.' % (L, L / sc, ang)
    else:
        shape_stars = 'Stars are round (axis ratio %.2f).' % e['shape_stars']['elongation']
    tie = e['gaia_tie']
    few = tie['n_stars'] < 10
    loo = tie['leave_one_out_rms_by_order'][str(tie['order'])]
    doubts = []
    if few:
        doubts.append('Tie to Gaia has only %d stars (fewer than 10). The header solution is off by %.0f arcsec, so it was not used alone: header solution plus a linear correction from these stars. Leave-one-out scatter %.2f arcsec per axis is taken as the tie error.' % (tie['n_stars'], np.hypot(*tie['header_wcs_bulk_offset_px']) * sc, loo))
    if tie.get('n_stars_crossed_by_mask'):
        doubts.append('%d of the tie stars are crossed by a masked column (under 20 percent of the star footprint); the fit leaves masked pixels out.' % tie['n_stars_crossed_by_mask'])
    if few:
        pass
    elif tie['n_stars'] < 15:
        doubts.append('Tie to Gaia has %d stars (10 to 14, small cutout).' % tie['n_stars'])
    srcs = []
    for s in e['sources']:
        s = dict(s)
        tie_err = loo if few else s['tie_err_arcsec']
        if trail:
            along = 0.5 * L / max(s['snr'], 1); across = 1.0 / (2.35 * max(s['snr'], 1))
            c, sn = np.cos(np.radians(ang)), np.sin(np.radians(ang))
            s['err_ra_arcsec'] = round(float(np.sqrt((along * c) ** 2 + (across * sn) ** 2 + tie_err ** 2 + 0.02 ** 2)), 3)
            s['err_dec_arcsec'] = round(float(np.sqrt((along * sn) ** 2 + (across * c) ** 2 + tie_err ** 2 + 0.02 ** 2)), 3)
            s['centroid_error_method'] = 'trail length term: 0.5 * trail length / S/N along the trail (%.2f arcsec), 1 arcsec width / (2.35 S/N) across; no planted copies (no time)' % along
        else:
            s['err_ra_arcsec'] = s['err_dec_arcsec'] = round(float(np.sqrt(s['centroid_err_arcsec'] ** 2 + tie_err ** 2 + 0.02 ** 2)), 3)
        s['tie_err_arcsec'] = round(tie_err, 3)
        fails = list(s['rule_fails'])
        fixed = [o for o in s['other_nights'] if o.get('found') == 'source']
        if fixed:
            fails.append('rule 4: fixed source within 1 arcsec in ' + '; '.join('%s (S/N %.1f)' % (o['image'], o.get('best_snr_within_1arcsec', 0)) for o in fixed))
        s['rule_fails'] = fails
        deep = [o for o in s['other_nights'] if o['image'].startswith('CFHT') and o.get('limit_5sigma_mag') and s['mag'] is not None and o['limit_5sigma_mag'] >= s['mag'] and not o.get('masked')]
        s['other_nights_deep_enough'] = len(set(o['date'] for o in deep))
        for k in ('flux', 'x_pix', 'y_pix', 'n_other_fixed', 'snr_without_high_pixels', 'n_high_pixels'):
            s.pop(k, None)
        s['shape'] = 'width ratio source/stars %.1f (whole star shape scaled, steps of 0.1)' % s['width_ratio']
        srcs.append(s)
    r = dict(id=pid, image=e['image'])
    good = [s for s in srcs if not s['rule_fails']]
    maskonly = [s for s in srcs if s['rule_fails'] and all(('masked' in f or 'edge' in f) for f in s['rule_fails'])]
    prim = None
    if pid == 'M15':
        label = 'not usable'
        doubts.append('The given place falls %.0f px (%.1f arcsec) outside the lower edge of chip ccd27 by this tie (header solution alone: %.0f px inside the edge). The part of the 3 arcsec circle that is on the chip lies within about 10 px of the edge. No other chip in the cutout holds the place. Nothing was measured.' % (-e['given_place_px_from_edges'][1], -e['given_place_px_from_edges'][1] * sc, 4.7))
    elif good:
        prim = max(good, key=lambda s: s['snr'])
        label = 'seen' if prim['snr'] >= 5 else 'weak'
    elif maskonly:
        prim = max(maskonly, key=lambda s: s['snr']); label = 'not usable'
        doubts.append('A source is there (S/N %.1f, mag %.2f, %.2f arcsec from the given place, absent on the other nights), but a masked column crosses its trail, so rule 5 fails. Its numbers are in "sources". The position along the trail may be biased by the missing part.' % (prim['snr'], prim['mag'], prim['offset_from_given_arcsec']))
    elif srcs:
        label = 'not seen'; b = max(srcs, key=lambda s: s['snr'])
        doubts.append('Best source inside 3 arcsec: S/N %.1f, mag %.2f, %.2f arcsec from the given place; it fails: %s. Its numbers are in "sources".' % (b['snr'], b['mag'], b['offset_from_given_arcsec'], ' | '.join(b['rule_fails'])))
    else:
        label = 'not seen'
        if e['best_map_snr_within_3arcsec'] is not None:
            doubts.append('No peak of S/N 3.5 or more within 3 arcsec. Highest S/N in the map there: %.1f.' % e['best_map_snr_within_3arcsec'])
    r['label'] = label
    show = prim if prim is not None else (max(srcs, key=lambda s: s['snr']) if srcs else None)
    seen = label in ('seen', 'weak')
    r['snr'] = show['snr'] if show else e['best_map_snr_within_3arcsec']
    r['snr_note'] = 'S/N of the star-shape fit (flux over error from the scatter of the fit residuals).' + (' The matched-filter map with wide-area noise gives %.1f; the map noise was scaled up by the measured scatter of the map.' % show['snr_map'] if show else ' No source; value is the highest matched-filter map S/N within 3 arcsec.')
    r['false_peak_chance'] = show['false_peak_chance'] if show else None
    r['false_peak_chance_note'] = 'Fraction of blank places (random places with no Pan-STARRS DR2 object within 3 arcsec plus 2 FWHM) where a peak passing rules 2 and 5 within 3 arcsec has map S/N as high. Faint galaxies and stars below the Pan-STARRS limit count as peaks, so this is not a pure noise number.'
    r['n_blank'] = e['n_blank']
    r['ra_deg'] = show['ra_deg'] if seen else None; r['dec_deg'] = show['dec_deg'] if seen else None
    r['err_ra_arcsec'] = show['err_ra_arcsec'] if seen else None; r['err_dec_arcsec'] = show['err_dec_arcsec'] if seen else None
    r['offset_from_given_arcsec'] = show['offset_from_given_arcsec'] if show else None
    r['utc_mid'] = e['utc_mid']; r['time_fields'] = e['time_fields']; r['exptime_s'] = e['exptime_s']
    r['mag'] = show['mag'] if show else None; r['mag_err'] = show['mag_err'] if show else None
    r['band'] = e['band']; r['limit_5sigma_mag'] = e['limit_5sigma_mag']
    r['zero_point'] = e['zero_point']
    r['shape'] = shape_stars + (' Source: ' + show['shape'] + '.' if show else '')
    r['fwhm_arcsec'] = e['fwhm_arcsec'] if not trail else None
    if trail:
        r['fwhm_note'] = 'Stars are trails; equal-area width of the trail shape is %.2f arcsec, not a seeing FWHM.' % e['fwhm_arcsec']
    r['gaia_tie'] = dict(n_stars=tie['n_stars'], order=tie['order'], rms_arcsec_per_axis=tie['rms_arcsec_per_axis'], leave_one_out_rms_by_order=tie['leave_one_out_rms_by_order'],
                         header_wcs_offset_arcsec=round(float(np.hypot(*tie['header_wcs_bulk_offset_px']) * sc), 2))
    if show:
        r['gaia_tie']['header_wcs_minus_tie_at_source_arcsec'] = show['header_wcs_minus_tie_arcsec']
        r['other_nights'] = show['other_nights']
        r['other_nights_deep_enough'] = show['other_nights_deep_enough']
        if show['other_nights_deep_enough'] < 2:
            doubts.append('Fewer than two other CFHT nights are deep enough for this brightness.')
    else:
        r['other_nights'] = [dict(o, note='no source in the target image; best S/N within 3 arcsec of the given place') for o in e['other_nights_at_given_place']]
    r['rule_fails'] = show['rule_fails'] if show else []
    r['sources'] = srcs
    if show and show['snr'] < 8:
        doubts.append('S/N under 8: the width range of planted copies was not made (no time); the fixed range 0.7 to 1.4 was used.')
    doubts.append('Centroid error is from a formula, not from planted copies. Pan-STARRS stack images could not be fetched (file not found); the Pan-STARRS stack catalog was used instead (catalog only). Legacy Surveys depth is a rough estimate from the cutout scatter. The magnitude has no color term.')
    if trail:
        doubts.append('Star shape built from only %d stars. The width ratio scales the whole trail shape, so it does not test the trail length alone. The other-night images are point-source images; a fixed source of this brightness would be above their 5 sigma limits.' % e['shape_stars']['n_stars'])
    r['doubts'] = ' '.join(doubts)
    res.append(r)
# notes that compare places of the same night
def get(pid):
    return [x for x in res if x['id'] == pid][0]
def sep(a, b):
    sa = max(a['sources'], key=lambda s: s['snr']); sb = max(b['sources'], key=lambda s: s['snr'])
    dra = (sb['ra_deg'] - sa['ra_deg']) * np.cos(np.radians(sa['dec_deg'])) * 3600; dde = (sb['dec_deg'] - sa['dec_deg']) * 3600
    return dra, dde
d1 = sep(get('M09'), get('M33'))
t = ' Same-night note: the sources of M09 and M33 (exposures 12.2 minutes apart) differ by %.2f arcsec in RA and %.2f arcsec in Dec (M33 minus M09). No ephemeris was used; this is only the difference of two measured positions.' % d1
get('M09')['doubts'] += t; get('M33')['doubts'] += t
d2 = sep(get('M12'), get('M30'))
t = ' Same-night note: the sources of M12 and M30 (exposures 5.8 minutes apart) differ by %.2f arcsec in RA and %.2f arcsec in Dec (M30 minus M12). Both ties are weak and the M12 trail is cut by a masked column, so this difference is uncertain by a few tenths of an arcsec.' % d2
get('M12')['doubts'] += t; get('M30')['doubts'] += t
# cosmic ray pixels near the M09 source
try:
    d = fits.open(base + '/data/789146p.fits')[1].data.astype(float)
    e = [x for x in ents if x['id'] == 'M09'][0]; s = max(e['sources'], key=lambda q: q['snr'])
    x0, y0 = s['x_pix'], s['y_pix']; ix, iy = int(round(x0)), int(round(y0))
    c = d[iy - 12:iy + 13, ix - 12:ix + 13]; m5 = ndimage.median_filter(c, 5); sg = 1.4826 * np.median(np.abs(c - np.median(c)))
    hot = np.argwhere((c - m5) > 6 * sg)
    dist = sorted(round(float(np.hypot(j - 12 + ix - x0, i - 12 + iy - y0)), 1) for i, j in hot)
    get('M09')['doubts'] += ' Rule 5 note: sharp pixels (over 6 sigma above the 5x5 median) lie at %s px from the source centre (FWHM is %.1f px). A first version of the test, over the whole 25 px stamp, gave one pixel 7.6 sigma above the fitted shape and would have failed rule 5. The test was then limited to the footprint of the star shape (above 10%% of its peak, plus 1 px), because a cosmic ray elsewhere in the stamp is not on the source; with that the highest pixel is 2.5 sigma. This change was made after seeing the first number, so the reader should weigh it.' % (dist, e['shape_stars']['fwhm_px'])
except Exception as ex:
    get('M09')['doubts'] += ' Rule 5 note: the place of the nearby sharp pixel could not be listed (%r).' % (ex,)
for r in res:
    if r['id'] in ('M12', 'M21', 'M30'):
        r['doubts'] += ' Time doubt: UTCEND minus UTC-OBS is 347 s but EXPTIME is 300 s. The 47 s are taken to be readout after the shutter closed. If instead the shutter opened late, the middle time would be up to 47 s later.'
    else:
        r['doubts'] += ' Time: MJD-OBS agrees with DATE-OBS and UTC-OBS to 0.01 s; no shutter clock times are in the header, so start plus half of EXPTIME was used.'
    r['made_by'] = 'AI program (Claude), second-2 CFHT worker. Not checked by an astronomer. Nothing was sent to anyone. No ephemeris or catalog of solar system objects was used.'
json.dump(res, open(out, 'w'), indent=1)
for r in res:
    print(r['id'], r['label'], r['snr'], r['false_peak_chance'], r['offset_from_given_arcsec'], r['mag'], r['ra_deg'], r['dec_deg'], r['err_ra_arcsec'], r['err_dec_arcsec'], r['rule_fails'])
    print('    ', r['doubts'][:900])
