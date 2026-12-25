"""Applies RULES.md to the measurements and writes positions.json (no orbit is fitted here). lock.py WORKDIR"""
import sys, json, os, datetime; W = sys.argv[1] + '/'; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P, X = [], []; cells = []
for g in json.load(open('second/images.json')):
    i = g['id']; f = W + f'out/{i}.json'
    if not g.get('utc_mid'): X.append(dict(object=g['object'], image=i, stn=g['stn'], label='not measured', reason=g['status'])); continue
    o = json.load(open(f)); why = []; w0, w1 = 0.7, 1.4
    if o['sn'] < 8: w0, w1 = min(w0, o['planted_width95'][0]), max(w1, o['planted_width95'][1])
    if not w0 <= o['width'] <= w1: why.append('rule 2: width %.2f, allowed %.2f to %.2f' % (o['width'], w0, w1))
    if o['gaia_nearest'][0] < 1.5 * o['fwhm']: why.append('rule 3: Gaia star at %.1f arcsec' % o['gaia_nearest'][0])
    ot = [q for q in o['others'] if 'sn_max_1as' in q and q['sn_max_1as'] == q['sn_max_1as'] and q['masked_1as'] < .3]; deep = [q for q in ot if q['object_would_have'] >= 5]
    hit = [q for q in deep if q['sn_max_1as'] >= 3.5]
    if hit: why.append('rule 4: a fixed source within 1 arcsec: ' + '; '.join('%s S/N %.1f, the object would have %.0f' % (q['image'].replace('.fits', ''), q['sn_max_1as'], q['object_would_have']) for q in hit))
    if o['edge_px'] < 10: why.append('rule 5: edge')
    if (o['masked_in_half'] if o['stn'] == 'F51' else o['masked_in_fwhm']) > 0: why.append('rule 5: masked pixel')
    if o['hot'] > 5: why.append('rule 5: hot pixel')
    if o['n_gaia'] < 15: why.append('fewer than 15 Gaia stars')
    if o['off_total'] > o['search_radius'] + .3: why.append('outside the search radius')
    lab = 'not seen' if o['sn'] < 3.5 else 'fails rules' if why else 'seen' if o['sn'] >= 5 else 'weak'
    nights = {q['image'][:30] for q in deep if 'warp' in q['image'] or 'cfht' in q['image'] or 'g96' in q['image']}
    r = dict(object=o['object'], image=i, stn=o['stn'], utc_mid=o['utc_mid'], ra_deg=round(o['ra'], 7), dec_deg=round(o['dec'], 7), rms_ra=round(o['rms_ra'], 3), rms_dec=round(o['rms_dec'], 3), sn=round(o['sn'], 1), chance_of_false_peak=round(o['chance_false'], 3), label=lab, reason='; '.join(why), band=o['band'], exptime_s=o['exptime'], time_from=g['time_from'], chip=o['chip'],
             measured_minus_predicted=[round(o['off_E'], 3), round(o['off_N'], 3)], predicted_ellipse=[round(v, 3) for v in o['ellipse']], centroid=[round(v, 3) for v in o['centroid']], tie=[round(v, 4) for v in o['tie']], floor=round(o['floor'], 3), n_gaia=o['n_gaia'], order=o['order'], fwhm_arcsec=round(o['fwhm'], 2), width_over_stars=round(o['width'], 2), planted_width95=[round(v, 2) for v in o['planted_width95']], hottest_pixel_sigma=round(o['hot'], 1), edge_px=round(o['edge_px']), gaia_nearest_arcsec_G=[round(v, 1) for v in o['gaia_nearest']], magnitude_on_Gaia_G_scale=round(o['mag_on_gaia_G_scale'], 2), limit_5sigma=round(o['limit5_G_scale'], 2),
             same_place_elsewhere=[dict(image=q['image'].replace('.fits', ''), sn_max=round(q['sn_max_1as'], 1), object_would_have=round(q['object_would_have'], 1)) for q in ot], single_other_nights_deep_enough=len(nights))
    P.append(r); cells.append((r, plt.imread(W + f'out/{i}.png'))); print('%-52s %-11s S/N %5.1f  %s' % (i, lab, o['sn'], '; '.join(why)[:200]))
json.dump(dict(status='made by an AI program; no astronomer has checked it; nothing was sent to anyone', locked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()[:19] + 'Z', note='locked before any orbit was fitted to these positions. label: seen (S/N at least 5), weak (3.5 to 5), fails rules (a source is there, but a rule fails; position given, not used in the main fit)', positions=P, not_measured=X), open('second/positions.json', 'w'), indent=1)
fig, ax = plt.subplots(6, 4, figsize=(15, 12)); [a.axis('off') for a in ax.flat]
for a, (r, im) in zip(ax.flat, cells): a.imshow(im); a.set_title('%s %s %s S/N %.1f %s' % (r['object'], r['stn'], r['utc_mid'][:10], r['sn'], r['label']), fontsize=8)
fig.tight_layout(); fig.savefig('second/stamps.png', dpi=75)
