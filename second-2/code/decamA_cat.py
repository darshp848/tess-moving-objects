"""Catalog step of rule 4 for the lead's DECam places, run after decamA_measure.py: Legacy Surveys DR10 catalog within 1 arcsec of each source.
Usage: python3 decamA_cat.py DATADIR OUT.json CFG.json   (rewrites OUT.json)"""
import sys, json
sys.argv = sys.argv[:4]; import decamA_measure as m
O = json.load(open(sys.argv[2])); cfg = json.load(open(sys.argv[3])); IN = {p['id']: g.get('in_dr10', False) for g in cfg for p in g['places']}
for o in O:
    for q in o['sources']:
        cat = m.legacy_cat(q['ra_deg'], q['dec_deg']); ind = IN[o['id']]
        if cat is None: q['doubts'].append('Legacy DR10 catalog lookup failed'); continue
        q['other_nights'].append(dict(image='Legacy Surveys DR10 catalog (catalog only; stack of many nights%s)' % ('; contains the measured exposure' if ind else ''), found_within_1arcsec=cat or 'nothing'))
        if cat and not ind: q['rule_fails'].append('rule 4: Legacy Surveys DR10 catalog source within 1 arcsec: ' + cat); q['label'] = 'not seen'
        elif cat: q['doubts'].append('Legacy DR10 catalog has a source within 1 arcsec (%s), but that stack contains this exposure' % cat)
    S = o['sources']
    if S:
        good = [q for q in S if q['label'] in ('seen', 'weak')]; b = max(good or S, key=lambda q: q['snr'])
        for k in ('label', 'snr', 'ra_deg', 'dec_deg', 'err_ra_arcsec', 'err_dec_arcsec', 'offset_from_given_arcsec', 'mag', 'mag_err', 'shape', 'other_nights', 'rule_fails', 'centroid_error_from'): o[k] = b[k]
        o['doubts'] = b['doubts'] + (['%d sources of S/N >= 3.5 inside 3 arcsec; all are listed' % len(S)] if len(S) > 1 else [])
        if b['label'] == 'not seen': o['doubts'].append('a source is there but fails: ' + '; '.join(b['rule_fails']))
    print(o['id'], o['label'], o.get('snr'), o.get('rule_fails'), o['doubts'])
json.dump(O, open(sys.argv[2], 'w'), indent=1)
