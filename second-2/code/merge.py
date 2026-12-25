"""Joins the three parts into second-2/positions.json (the locked file) and prints the table for RESULT.md. Usage: merge.py LIST.json"""
import json, sys, os
L = json.load(open(sys.argv[1])); P = {}
for f in ('cfht', 'decamA', 'decamB'):
    fn = 'second-2/parts/%s.json' % f
    if os.path.exists(fn):
        for o in json.load(open(fn)): o['measured_by'] = f; P[o['id']] = o
KEYS = ['id', 'image', 'band', 'label', 'snr', 'false_peak_chance', 'false_peak_chance_noise_only', 'n_blank', 'ra_deg', 'dec_deg', 'err_ra_arcsec', 'err_dec_arcsec', 'centroid_error_from', 'offset_from_given_arcsec', 'utc_mid', 'time_fields', 'exptime_s',
        'mag', 'mag_err', 'limit_5sigma_mag', 'shape', 'fwhm_arcsec', 'gaia_tie', 'other_nights', 'rule_fails', 'doubts', 'failed_source', 'label_by_strict_reading_of_rule_4', 'sources', 'measured_by']
out = []
for p in L:
    o = P.get(p['id'])
    if o is None: o = dict(id=p['id'], image=p['image'], band=p['band'], label='not measured', doubts=['not finished before the lock at 02:35 UTC'])
    if o['id'] == 'M04' and o.get('sources'):
        # Reading fixed in the header of decamA_measure.py (commit b6faec7, pushed before any image was opened): a stack that contains
        # the measured exposure (here also three more of the same night) cannot fail a place alone. The worker used the strict reading.
        q = o['sources'][0]; o['label_by_strict_reading_of_rule_4'] = o['label']; o['label'] = q['label'] = 'seen'
        for k in ('ra_deg', 'dec_deg', 'err_ra_arcsec', 'err_dec_arcsec'): o[k] = q[k]
        o['rule_fails'] = []; o['doubts'] = 'LABEL DEPENDS ON A READING OF RULE 4. Strict reading: not seen, because the Legacy DR10 r stack shows S/N 7.2 within 1 arcsec. Reading used (written down before any image was opened, commit b6faec7): that stack holds this exposure and three more of the same night, so it cannot fail the place alone; the two deep-enough single exposures of other nights show nothing (S/N 1.7 and 1.8). S/N is only 5.4. ' + str(o['doubts'])
    if o.get('ra_deg') is None and o.get('sources'):
        q = max(o['sources'], key=lambda q: q.get('snr') or 0)
        o['failed_source'] = dict(note='A source is in the image but a rule failed, so the label is not "seen". Its numbers, for the reader:', **{k: q.get(k) for k in ('snr', 'ra_deg', 'dec_deg', 'err_ra_arcsec', 'err_dec_arcsec', 'mag', 'offset_from_given_arcsec')}, rule_fails=o.get('rule_fails'), label_if_that_rule_is_dropped=q.get('label_if_mask_128_and_same_night_stack_band_are_not_counted'))
    if isinstance(o.get('doubts'), list): o['doubts'] = ' '.join(o['doubts'])
    e = {k: o.get(k) for k in KEYS}; e['given_ra_deg'], e['given_dec_deg'] = p['ra_deg'], p['dec_deg']
    for k in o:
        if k not in e: e.setdefault('more', {})[k] = o[k]
    out.append(e)
doc = dict(note='Locked file of session second-2: blind measurement of 33 places. Made by an AI program (Claude). No astronomer has checked it. Nothing was sent to anyone. Rules: second-2/RULES.md. Labels: seen, weak, not seen, not usable, not measured. Positions are J2000 (ICRS, tied to Gaia DR3 at the date of the image). One image is never a discovery; "seen" means only that a point source is in this one image and is absent on the other nights named.', places=out)
json.dump(doc, open('second-2/positions.json', 'w'), indent=1)
f = lambda v, n=2: '-' if v is None else (('%.' + str(n) + 'f') % v if isinstance(v, (int, float)) else str(v))
print('| id | image | label | S/N | false peak | RA (deg) | Dec (deg) | err RA, Dec (arcsec) | middle of exposure (UTC) | mag | from given place (arcsec) |'); print('|---|---|---|---|---|---|---|---|---|---|---|')
for e in out:
    im = e['image'].replace('Blanco DECam, ', 'DECam ').replace('CFHT MegaCam, archive CADC, file ', 'CFHT ').replace('exposure ', '').replace(', detector', ''); im = im.replace('Blanco DECam ', 'DECam ').replace('detector ', '').replace('MegaCam ', '').split(' (Legacy')[0].split(', extension')[0]; im = im.split(' (the first')[0].replace('NOIRLab archive, file ', '') + (' N10' if 'c4d_' in im else '')
    fs = e.get('failed_source')
    if fs: e = dict(e, label=e['label'] + ' (source there, rule failed)', ra_deg=fs['ra_deg'], dec_deg=fs['dec_deg'], err_ra_arcsec=fs['err_ra_arcsec'], err_dec_arcsec=fs['err_dec_arcsec'])
    print('| %s | %s | %s | %s | %s | %s | %s | %s, %s | %s | %s %s | %s |' % (e['id'], im, e['label'], f(e['snr'], 1), f(e['false_peak_chance'], 3), f(e['ra_deg'], 7), f(e['dec_deg'], 7), f(e['err_ra_arcsec'], 3), f(e['err_dec_arcsec'], 3), e['utc_mid'] or '-', f(e['mag']), e['band'] if e['mag'] else '', f(e['offset_from_given_arcsec'])))
