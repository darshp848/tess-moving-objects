"""Apply the fixed rules to the raw measurements and write parts/decamB.json and the stamp figure.
Usage: python3 -I decamB_assemble.py OUTDIR PARTSDIR"""
import sys, json, numpy as np
OUT, PARTS = sys.argv[1], sys.argv[2]
IDS = ['M03', 'M04', 'M05', 'M06', 'M07', 'M08', 'M10', 'M11', 'M16', 'M19', 'M20', 'M24', 'M26', 'M28', 'M32']
PIX = 0.2626
GIVEN = {'M03': (163.68476, -4.60121), 'M05': (163.72632, -4.61035), 'M08': (163.71899, -4.60836), 'M20': (163.72302, -4.60924),
         'M26': (163.69205, -4.60342), 'M32': (163.68865, -4.60267), 'M04': (162.15485, -6.75277), 'M28': (162.15746, -6.74423),
         'M06': (164.40651, -2.39203), 'M16': (164.40302, -2.38478), 'M07': (161.66778, -6.65427), 'M10': (161.65756, -6.65676),
         'M24': (161.65737, -6.65655), 'M11': (164.20403, -4.69605), 'M19': (164.1982, -4.69359)}
PS1NOTE = 'depth not measured here; nominal 5 sigma stack depth is about 23.3 g, 23.2 r, 23.1 i, 22.3 z (from memory, not checked tonight)'
PS1LIM = dict(g=23.3, r=23.2, i=23.1, z=22.3)
r2 = lambda v, n=2: None if v is None else round(float(v), n)
res = []
for pid in IDS:
    o = json.load(open(f'{OUT}/raw_{pid}.json'))
    if 'utc_mid' not in o:
        res.append(dict(id=pid, label=o.get('label', 'not measured'), doubts=o.get('doubts'))); continue
    band = o['band']; t = o['gaia_tie']
    npar = (t['order'] + 1) * (t['order'] + 2) / 2 if t['order'] else 0
    tie_err = t['loo_rms_arcsec'] * np.sqrt(npar / t['n']) if t['order'] else 0.1
    same_night_bands = o.get('same_night_in_stack', [])
    if o.get('in_dr10_stack') and band not in same_night_bands: same_night_bands.append(band)
    sources = []
    for i, s in enumerate(o['_srcs']):
        fails = list(s['fails']); doubts = []; fails_strict_only = []
        n_deep = 0; on = []
        for q in o['other_nights']:
            if q.get('kind') == 'single exposure, other night':
                v = q['at_sources'][i]; lim = q.get('limit_5sigma_mag')
                deep = lim is not None and 'mag' in s and lim >= s['mag']
                n_deep += bool(deep)
                on.append(dict(image=q['image'], kind=q['kind'], hours_from_measured=q['hours_from_measured'], fwhm_arcsec=q['fwhm_arcsec'],
                               limit_5sigma_mag=lim, deep_enough_for_this_source=bool(deep),
                               best_snr_within_1arcsec_of_source=v, best_snr_within_3arcsec_of_given_place=q['max_snr_within_3arcsec_of_given']))
                if v is not None and v >= 3.5: fails.append(f'rule 4: fixed source S/N {v} within 1 arcsec in {q["image"]}')
            elif q.get('kind') == 'stack':
                v = q['at_sources'][i]
                on.append(dict(image=q['image'], kind='stack of many nights (counts as two nights); depth not measured, S/N from the scatter of the cutout smoothed to 1.2 arcsec',
                               holds_measured_exposure=o.get('in_dr10_stack'), bands_with_same_night_exposures_in_stack=same_night_bands,
                               best_snr_within_1arcsec_of_source=v, best_snr_within_3arcsec_of_given_place=q['max_snr_within_3arcsec_of_given']))
                n_deep += 2
                for b_, x in v.items():
                    if x is not None and x >= 3.5:
                        msg = f'rule 4: source of S/N {x} within 1 arcsec in the Legacy Surveys DR10 stack, band {b_}'
                        if b_ in same_night_bands:
                            msg += ' (this stack band holds exposures of the measured night, so the signal may be the same object)'
                            fails_strict_only.append(msg)
                        fails.append(msg)
            elif q.get('kind') == 'stack catalog':
                v = q['at_sources'][i]
                on.append(dict(image=q['image'], kind='catalog only; ' + PS1NOTE, deep_enough_for_this_source=bool('mag' in s and s['mag'] < PS1LIM[band]),
                               catalog_sources_within_1arcsec=v, catalog_sources_within_3arcsec_of_given_place=q['within_3arcsec_of_given']))
                if v: fails.append('rule 4: Pan-STARRS DR2 stack catalog source within 1 arcsec')
            else:
                on.append(dict(image=q.get('image'), found=q.get('found')))
        if n_deep < 2: doubts.append('fewer than two other nights deep enough')
        hard = [f for f in fails if f.startswith('rule 2') or f.startswith('rule 3') or f.startswith('rule 4')]
        mask = [f for f in fails if f.startswith('rule 5')]
        base = 'seen' if s['snr'] >= 5 else 'weak'
        if hard: label = 'not seen'
        elif mask: label = 'not usable'
        else: label = base
        alt = None
        if label != base:
            rest = [f for f in fails if f not in fails_strict_only and 'mask value 128' not in f]
            if not rest: alt = base
        cx, cy = s['cen_err_y_px'] * PIX, s['cen_err_x_px'] * PIX  # chip y runs along RA, chip x along Dec
        extra = 0.04 if band == 'g' else 0.0
        era = float(np.sqrt(cx ** 2 + tie_err ** 2 + 0.03 ** 2 + extra ** 2)); ede = float(np.sqrt(cy ** 2 + tie_err ** 2 + 0.03 ** 2 + extra ** 2))
        sources.append(dict(label=label, label_if_mask_128_and_same_night_stack_band_are_not_counted=alt, snr=r2(s['snr'], 1),
                            false_peak_chance=r2(s['fpc'], 4), false_peak_chance_noise_only=r2(s['fpc_neg'], 4),
                            ra_deg=round(s['ra'], 7), dec_deg=round(s['dec'], 7), err_ra_arcsec=r2(era, 3), err_dec_arcsec=r2(ede, 3),
                            error_parts=dict(centroid_ra=r2(cx, 3), centroid_dec=r2(cy, 3), centroid_from=s['cen_from'], tie=r2(tie_err, 3), floor=0.03, color_term_g=extra,
                                             note='root of the sum of squares; the long chip axis (y) runs along RA and x along Dec, so the y scatter of the planted copies is used for RA and the x scatter for Dec'),
                            offset_from_given_arcsec=r2(s['off'], 2), offset_ra_dec_arcsec=[r2(v, 2) for v in s['off_ra_dec']],
                            header_wcs_minus_own_tie_arcsec=[r2(v, 3) for v in s['hdr_minus_own']],
                            mag=r2(s.get('mag')), mag_err=r2(s.get('mag_err')), 
                            shape=dict(width_ratio_source_over_stars=r2(s['width_ratio']), allowed_range=s['width_allowed'], planted_copies_95pct_range=s['width_range95']),
                            pixels=dict(edge_distance_px=r2(s['edge_px'], 0), masked_pixels_within_1fwhm_other_than_128=s['masked_within_1fwhm'],
                                        pixels_with_mask_value_128_within_1fwhm=s['dq128_within_1fwhm'], mask_values_within_3fwhm=s['dq_values_within_3fwhm'],
                                        highest_pixel_above_fit_sigma=r2(s['max_resid_sigma'], 1)),
                            gaia_stars_within_1p5_fwhm=s['gaia_within_1p5fwhm'], nearest_gaia_star_arcsec=r2(s['nearest_gaia_arcsec'], 1),
                            other_nights=on, n_other_nights_deep_enough=n_deep, rule_fails=fails, doubts=doubts))
    order = {'seen': 0, 'weak': 1, 'not usable': 2, 'not seen': 3}
    sources.sort(key=lambda s: (order[s['label']], -s['snr']))
    e = dict(id=pid, image=o['image'], band=band, utc_mid=o['utc_mid'], exptime_s=o['exptime_s'], time_fields=o['time_fields'],
             fwhm_arcsec=o['fwhm_arcsec'], star_shape=f'round Moffat, beta 3, {o["psf"]}', limit_5sigma_mag=o['limit_5sigma_mag'],
             zero_point=dict(value=r2(o['zero_point']['value'], 3), err=r2(o['zero_point']['err'], 3), source=o['zero_point']['source'],
                             note='for the summed counts of the star-shape fit on this image'),
             gaia_tie=dict(n_stars=t['n'], order=t['order'], rms_arcsec=t['rms_arcsec'], leave_one_out_rms_arcsec=t['loo_rms_arcsec'], source=t['source']),
             n_blank=o['n_blank'], best_snr_anywhere_within_3arcsec=o['best_snr_map_within_3arcsec'],
             measured_exposure_is_in_dr10_stack=o.get('in_dr10_stack'), same_night_exposures_at_place=o.get('same_night_exposures'))
    doubts = ['No astronomer has checked this. Made by an AI program.',
              'false_peak_chance is the fraction of random clean places on the same chip whose best matched-filter S/N within 3 arcsec is as high; real stars and galaxies are among them, so it is an upper bound for noise. false_peak_chance_noise_only uses the sign-flipped map. The source S/N is from the refined fit and can be a little higher than the map value it is compared with.']
    if pid == 'M04': doubts.append('The other-night exposure 820539 S27 (r, 175 s, 2019-02-07) was not served by the viewer (status 500, three tries); 803305 S30 was used in its place.')
    if sources:
        p = sources[0]
        e.update(label=p['label'], snr=p['snr'], false_peak_chance=p['false_peak_chance'],
                 ra_deg=p['ra_deg'] if p['label'] in ('seen', 'weak') else None, dec_deg=p['dec_deg'] if p['label'] in ('seen', 'weak') else None,
                 err_ra_arcsec=p['err_ra_arcsec'], err_dec_arcsec=p['err_dec_arcsec'], offset_from_given_arcsec=p['offset_from_given_arcsec'],
                 mag=p['mag'], mag_err=p['mag_err'], shape=p['shape'], other_nights=p['other_nights'], rule_fails=p['rule_fails'])
        if p['label'] == 'not usable':
            doubts.insert(0, f'A point source of S/N {p["snr"]} is at RA {p["ra_deg"]} Dec {p["dec_deg"]}, {p["offset_from_given_arcsec"]} arcsec from the given place, mag {p["mag"]} {band}. '
                          'It is labelled not usable only because the data-quality image of the pipeline marks its pixels with value 128 (rule 5, mask). '
                          'Value 128 is bit 7, named TRANS, multi-exposure transient, on the Legacy Surveys DR10 bitmask page (read on 25 December 2026): the pipeline marks pixels that differ between exposures. A moving object would get this flag; so would some image faults. '
                          'The pixel values under the flag look like a normal star image (shape and residuals pass). Without the mask rule the label would be: ' + str(p['label_if_mask_128_and_same_night_stack_band_are_not_counted']) + '. Position and errors are in the sources list.')
        if p['label'] == 'not seen':
            doubts.insert(0, f'A source of S/N {p["snr"]} is at RA {p["ra_deg"]} Dec {p["dec_deg"]}, {p["offset_from_given_arcsec"]} arcsec from the given place, mag {p["mag"]} {band}, but it fails: ' + '; '.join(p['rule_fails'])
                          + ('. If the stack band that holds same-night exposures were not counted, the label would be: ' + p['label_if_mask_128_and_same_night_stack_band_are_not_counted'] if p['label_if_mask_128_and_same_night_stack_band_are_not_counted'] else ''))
        doubts += p['doubts']
        e['sources'] = sources
    else:
        on = []
        for q in o['other_nights']:
            if q.get('kind') == 'single exposure, other night':
                on.append(dict(image=q['image'], kind=q['kind'], limit_5sigma_mag=q.get('limit_5sigma_mag'), fwhm_arcsec=q.get('fwhm_arcsec'),
                               best_snr_within_3arcsec_of_given_place=q['max_snr_within_3arcsec_of_given']))
            elif q.get('kind') == 'stack':
                on.append(dict(image=q['image'], kind='stack of many nights', best_snr_within_3arcsec_of_given_place=q['max_snr_within_3arcsec_of_given']))
            elif q.get('kind') == 'stack catalog':
                on.append(dict(image=q['image'], kind='catalog only', catalog_sources_within_3arcsec_of_given_place=q['within_3arcsec_of_given']))
            else: on.append(dict(image=q.get('image'), found=q.get('found')))
        e.update(label='not seen', snr=o['best_snr_map_within_3arcsec'], false_peak_chance=None, ra_deg=None, dec_deg=None, err_ra_arcsec=None, err_dec_arcsec=None,
                 offset_from_given_arcsec=None, mag=None, mag_err=None, shape=None, other_nights=on, rule_fails=[])
        if o['best_snr_map_within_3arcsec'] is not None and o['best_snr_map_within_3arcsec'] >= 3.5:
            doubts.insert(0, 'The matched-filter map reaches 3.5 at the rim of the 3 arcsec circle, but the fitted centre of that peak is outside 3 arcsec (3.06 arcsec in the first run), so it is not counted. The stack image shows a fixed source there (see other_nights).')
        doubts.insert(0, f'No source of S/N 3.5 or more with its centre within 3 arcsec. The best matched-filter value there is {o["best_snr_map_within_3arcsec"]}; snr gives that value. The 5 sigma limit at the place is {o["limit_5sigma_mag"]} {band}.')
    if pid == 'M04':
        try:
            sn = json.load(open(f'{OUT}/m04_same_night.json'))
            e['same_night_check_not_counted_for_rule_4'] = sn
            doubts.insert(1, 'Extra check, not counted for rule 4: the same source is in the two neighbouring exposures of the same night, 414277 (S/N %.2f) and 414279 (S/N %.2f), one minute before and after. So it is a sky source of that night, not a noise peak. Two other-night single exposures deep enough for it (541753, limit 22.86, and 803305, limit 23.72) show nothing (S/N 1.7 and 1.78). The r stack holds the four exposures of the measured night (414276 to 414279), which can explain the stack signal; this was not proven. By the letter of rule 4 the stack signal fails the place, so the label stays not seen.' % (sn[0]['best_snr_within_1arcsec_of_source'], sn[1]['best_snr_within_1arcsec_of_source']))
        except Exception as ex: pass
    e['doubts'] = ' '.join(doubts)
    keys = ['id', 'image', 'label', 'snr', 'false_peak_chance', 'n_blank', 'ra_deg', 'dec_deg', 'err_ra_arcsec', 'err_dec_arcsec', 'offset_from_given_arcsec',
            'utc_mid', 'time_fields', 'exptime_s', 'mag', 'mag_err', 'band', 'limit_5sigma_mag', 'shape', 'fwhm_arcsec', 'gaia_tie', 'other_nights', 'rule_fails', 'doubts']
    res.append({**{k: e.get(k) for k in keys}, **{k: v for k, v in e.items() if k not in keys}})
json.dump(res, open(f'{PARTS}/decamB.json', 'w'), indent=1)
for e in res:
    print(e['id'], e['label'], e['snr'], e['false_peak_chance'], e['offset_from_given_arcsec'], e['mag'], e['utc_mid'], '|', '; '.join(e['rule_fails'])[:150])
# stamps
try:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(len(IDS), 4, figsize=(6.4, 1.6 * len(IDS)))
    for i, pid in enumerate(IDS):
        z = np.load(f'{OUT}/stamps_{pid}.npz'); e = res[i]
        for j in range(4):
            a = ax[i, j]; a.set_xticks([]); a.set_yticks([])
            if j < len(z.files):
                a.imshow(z[z.files[j]], origin='lower', cmap='gray_r', vmin=-2, vmax=6)
                a.add_patch(plt.Circle((20, 20), 3 / PIX, fill=False, color='r', lw=0.5))
                a.set_title((pid + ' ' + e['label'] + ' ' if j == 0 else '') + z.files[j].replace('_', ' '), fontsize=5)
    fig.suptitle('decamB stamps, 10.8 arcsec across, chip pixels (x right, y up), given place at centre, circle 3 arcsec.\nFirst column measured exposure, others other nights. Grey scale -2 to 6 sigma.', fontsize=6)
    fig.savefig(f'{PARTS}/decamB_stamps.png', dpi=75)
    print('png ok')
except Exception as ex: print('png failed', ex)
