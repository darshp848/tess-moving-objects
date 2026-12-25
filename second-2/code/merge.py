"""Joins the three parts into second-2/positions.json (the locked file) and prints the table for RESULT.md. Usage: merge.py LIST.json"""
import json, sys, os
L = json.load(open(sys.argv[1])); P = {}
for f in ('cfht', 'decamA', 'decamB'):
    fn = 'second-2/parts/%s.json' % f
    if os.path.exists(fn):
        for o in json.load(open(fn)): o['measured_by'] = f; P[o['id']] = o
KEYS = ['id', 'image', 'band', 'label', 'snr', 'false_peak_chance', 'false_peak_chance_noise_only', 'n_blank', 'ra_deg', 'dec_deg', 'err_ra_arcsec', 'err_dec_arcsec', 'centroid_error_from', 'offset_from_given_arcsec', 'utc_mid', 'time_fields', 'exptime_s',
        'mag', 'mag_err', 'limit_5sigma_mag', 'shape', 'fwhm_arcsec', 'gaia_tie', 'other_nights', 'rule_fails', 'doubts', 'sources', 'measured_by']
out = []
for p in L:
    o = P.get(p['id'])
    if o is None: o = dict(id=p['id'], image=p['image'], band=p['band'], label='not measured', doubts=['not finished before the lock at 02:35 UTC'])
    e = {k: o.get(k) for k in KEYS}; e['given_ra_deg'], e['given_dec_deg'] = p['ra_deg'], p['dec_deg']
    for k in o:
        if k not in e: e.setdefault('more', {})[k] = o[k]
    out.append(e)
doc = dict(note='Locked file of session second-2: blind measurement of 33 places. Made by an AI program (Claude). No astronomer has checked it. Nothing was sent to anyone. Rules: second-2/RULES.md. Labels: seen, weak, not seen, not usable, not measured. Positions are J2000 (ICRS, tied to Gaia DR3 at the date of the image). One image is never a discovery; "seen" means only that a point source is in this one image and is absent on the other nights named.', places=out)
json.dump(doc, open('second-2/positions.json', 'w'), indent=1)
f = lambda v, n=2: '-' if v is None else (('%.' + str(n) + 'f') % v if isinstance(v, (int, float)) else str(v))
print('| id | image | label | S/N | false peak | RA (deg) | Dec (deg) | err RA, Dec (arcsec) | middle of exposure (UTC) | mag | from given place (arcsec) |'); print('|---|---|---|---|---|---|---|---|---|---|---|')
for e in out:
    im = e['image'].replace('Blanco DECam, ', 'DECam ').replace('CFHT MegaCam, archive CADC, file ', 'CFHT ').replace('exposure ', '').replace(', detector', ''); im = im.split(' (the first')[0].replace('NOIRLab archive, file ', '') + (' N10' if 'c4d_' in im else '')
    print('| %s | %s | %s | %s | %s | %s | %s | %s, %s | %s | %s %s | %s |' % (e['id'], im, e['label'], f(e['snr'], 1), f(e['false_peak_chance'], 3), f(e['ra_deg'], 7), f(e['dec_deg'], 7), f(e['err_ra_arcsec'], 3), f(e['err_dec_arcsec'], 3), e['utc_mid'] or '-', f(e['mag']), e['band'] if e['mag'] else '', f(e['offset_from_given_arcsec'])))
