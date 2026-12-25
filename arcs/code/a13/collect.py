"""Collects all lists and measurements of A13 into arcs/work/A13_exposures.json and A13_new.json"""
import json, re, numpy as np; from collections import Counter
R = '/home/user/tess-moving-objects/arcs/work/'; D = '/tmp/w/a13/'; J = lambda f: json.load(open(f)); out = []; M = dict(g=23.05, r=22.46, i=22.2, z=22.02, u=24.5)
def add(utc, tel, i, band, exp, esn, meas, st, why, **k): out.append(dict(utc=utc, telescope=tel, id=i, band=band, exptime_s=exp, expected_sn=esn, measured_sn_or_limit=meas, status=st, reason=why, **k))
# Subaru HSC
for q in J(D+'hsc_chip.json'):
    if q['sep'] > .86: st, why, e = 'off the detectors', 'place outside the round field', None
    else:
        b = q['filter'][4]; d = np.interp(int(q['mid'][:4])+(int(q['mid'][5:7])-1)/12, [2020, 2021, 2022, 2023, 2024, 2025], [-.14, -.19, -.23, -.28, -.32, -.36]); m = M[b]+d; lim = {'g': 26.5-1.25*np.log10(600/q['exptime'])-.3, 'z': 25.2-1.25*np.log10(1200/q['exptime'])-.5}[b]; e = round(float(5*10**(.4*(lim-m))))
        near = q['edge_px'] < 310 or q['sep'] > .75; st = 'not reachable' if q['edge_px'] > 0 else 'probably in a gap between detectors'; why = 'raw data at SMOKA need an account; '+('place %d pixels from a detector edge by the header map, which leaves out the lens distortion, and %.2f deg from the center: may miss the detector' % (q['edge_px'], q['sep']) if near else 'place on a detector')
    add(q['mid'], 'Subaru HSC', q['exposure'], q['filter'], q['exptime'], e, None, st, why, frame=q['frame'], object_ra=round(q['ra'], 5), object_dec=round(q['dec'], 5), err_arcsec=[round(x, 2) for x in q['err']], xy=q['xy'], edge_px=q['edge_px'], field=q['object'], proposal=q['prop'], airmass=q['airmass'])
# CADC list
old = {'2229463': 11.8, '2229464': None, '2229465': 40.0, '2229723': 41.2}
used = {'k4m_170203_051656', 'k4m_151124_084104', 'k4m_151124_084729', 'ksb_160204_050339', 'ksb_160213_040436', 'ksb_170214_043324'}
mine = {k: J(D+f'out/{k}p.json') for k in ('2240964', '2241150')}; ul = {'2240964': 22.8, '2241150': 23.4}
for q in J('/tmp/w/q/hold_A13.json'):
    n = q['name']; b = q['band']; e = meas = None; x = float(q['exp']) or None
    if n in used: st, why = 'known', 'one of the 10 old positions'
    elif n in old: st, why, meas = 'known', 'one of the 10 old positions; measured again here as a test of the program and as another night', old[n]
    elif n in ('2229185', '2229186'): st, why, e = 'off the detectors', 'the outline at CADC holds the place, but it falls %s' % ('in the wide gap between two rows of detectors (28 pixels below ccd09)' if n == '2229185' else '223 pixels outside ccd37, on no detector'), None
    elif n in mine: st, why, e, meas = 'empty', 'opened; highest S/N within 1.5 arcsec %.1f' % (2.4 if n == '2240964' else 1.5), 1 if n == '2240964' else 2, '5 sigma limit u %.1f (header zero point)' % ul[n]
    elif 'CaHK' in b: st, why, e = ('listed only' if q['holds'] else 'off the image'), 'narrow filter (about 95 A), expected S/N under 1', '<1'
    elif n == 'k4m_160126_063207': st, why = 'failed before', 'mpc-1 rule 2: width 0.54 of the stars (limit 0.64), second code 0.64; not used again'
    elif n == 'ksb_160206_045351': st, why = 'failed before', 'star 4 arcsec away and too wide; not used again'
    elif n == 'ksb_160210_041548': st, why = 'off the detectors', '11 to 14 pixels off CCD4 (DR6, DR8, DR9 tables)'
    elif n == 'ksb_170223_043544': continue
    elif n == 'ksb_170320_025939' : st, why = 'failed before', 'width 1.45, limit 1.40'
    elif q['holds'] and n[:6] == 'ksb_15': st, why, e = 'not reachable', 'raw only, at NOIRLab; CADC links to NOIRLab and has no copy; not in the tables of the Legacy Surveys DR6, DR8 to DR11 (they start November 2015)', '4 to 8 if exposed like the Bok g images of 2016 (exposure time is not in the CADC list)'
    elif q['holds'] is False: st, why = 'off the image', 'the outline at CADC does not hold the place'
    else: st, why = 'listed only', ''
    add(q['utc'], {'MegaPrime': 'CFHT MegaCam', '90prime': 'Bok 90Prime', 'mosaic3': 'Mayall Mosaic3', 'GMOS-N': 'Gemini North GMOS'}[q['inst']], n, b, x, e, meas, st, why)
o = J(D+'out/90prime-78070052-CCD4.json'); add(o['mid'], 'Bok 90Prime', 'ksb_170223_043544 = 90prime-78070052-CCD4', 'g', 250., 2.5, 'S/N %.1f at %.2f arcsec from the place, width %.2f; 5 sigma limit g %.1f' % (o['sn'], np.hypot(o['off_e'], o['off_n']), o['width'], o['mag']-2.5*np.log10(5/o['sn'])), 'empty', 'clouds: zero point 24.21 where clear nights give 25.80, so the rough S/N of 7.6 in cand.json is too high. Pixels only in the DR8 layer of the viewer. Inside the old arc')
add('2017-03-20T02:59:39', 'Bok 90Prime', 'ksb_170320_025939 = 90prime-78320043-CCD1', 'r', 110.5, 7, 9.5, 'failed before', 'mpc-1 rule 2: width 1.45, limit 1.40; not used again')
for r in J(D+'ps1.json'): add(r['mjd'], 'Pan-STARRS1', r['shortname'], r['filter'], None, round(r['esn'], 1), None, 'listed only', 'expected S/N under 3', mjd=float(r['mjd']), mag_expected=round(r['mag'], 2))
for u, sn, e, mi in (('2020-12-19T08:40:45', 6.2, 4.4, [1.70, -.62]), ('2021-02-15T06:05:54', 5.8, 4.2, [.56, .42]), ('2024-03-12T05:22:21', 5.1, 4.3, [2.21, -.10])): add(u, 'Mt Lemmon G96', 'sum of four exposures', 'none', 120., e, sn, 'test only', 'sum of a night, not a single exposure', miss_east_north_arcsec=mi)
for q in J(D+'smoka.json'):
    if q[6] == 'KWF': add(q[2]+'T'+q[3], 'Kiso KWFC', q[1], 'g', float(q[4]), '<1', None, 'listed only', '1.05 m telescope; center %.2f deg from the place' % q[0])
json.dump(out, open(R+'A13_exposures.json', 'w'), indent=0); print(Counter((q['telescope'], q['status']) for q in out)); [print(q['id'], q['utc'], q['band'], q['expected_sn'], q['status'], q.get('edge_px'), q.get('frame')) for q in out if q['telescope'] == 'Subaru HSC' and q['expected_sn']]; [print(q) for q in out if q['status'] == 'listed only' and not q['reason']]
T = [dict(utc_mid=u, stn='G96', ra_deg=r, dec_deg=d, rms=e, sn=s, miss_east_arcsec=a, miss_north_arcsec=b, chi2_of_2=c) for u, r, d, e, s, a, b, c in (('2020-12-19T08:40:45Z', 120.84060, 40.38000, .30, 6.2, 1.70, -.62, 5.0), ('2021-02-15T06:05:54Z', 119.25497, 40.61999, .32, 5.8, .56, .42, 2.7), ('2024-03-12T05:22:21Z', 126.03415, 39.30006, .33, 5.1, 2.21, -.10, 2.5))]
json.dump({'A13': dict(object='A13', trkSub='TMOA13', positions=[], note='No single exposure outside the known list passed arcs/RULES.md. See A13_exposures.json and A13_notes.md.', tests_not_accepted=dict(what='Mt Lemmon, sums of four 30 s exposures, places from archive-hunt; compared with the orbit from the 10 old positions alone', rows=T))}, open(R+'A13_new.json', 'w'), indent=1)
