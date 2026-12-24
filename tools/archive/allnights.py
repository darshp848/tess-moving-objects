"""One table of all single nights: results/archive/single_nights_all.csv, and markdown rows on the screen. python allnights.py"""
import json, re, csv; from astropy.time import Time
R = '../../results/'; O = []; firm = {'ps1-night-55507-g', 'ps1-night-55857-r', 'ps1-night-56624-gr'}; weak17 = {'55764', '55839', '56468'}
for n, nm in (('s17', 'S17 object'), ('p4', 'peak 4')):
    for p in sorted(json.load(open(R + f'archive/{n}_positions.json')), key=lambda p: p['jd_mid']):
        if not p.get('use', True): continue
        img = p['image']; cam = {'645': 'SDSS', 'F51': 'Pan-STARRS', 'W84': 'DECam', 'I41': 'ZTF'}[p['site']]; k = len(p.get('images') or [1]); t = Time(p['jd_mid'], format='jd').iso; q = 'threshold' if (n == 's17' and any(w in p['image'] for w in weak17)) or (n == 'p4' and cam == 'Pan-STARRS' and p['image'] not in firm) else 'weak' if cam == 'ZTF' else 'holds'
        O.append((nm, t[:21], p['site'], cam, ('griz' if cam == 'SDSS' else p['image'].split('-')[-1] if cam in ('Pan-STARRS', 'ZTF') else p.get('filt') or ''), k, f"{p['ra']:.6f}", f"{p['dec']:+.6f}", f"{p['sig'][0]:.2f}", f"{p['sig'][1]:.2f}", f"{p['snr']:.1f}", q))
for l in open(R + 'followup/peak3_single_nights.md'):
    if l.startswith('<!-- css start'): break     # the Mt Lemmon section comes from the json files below
    c = [x.strip() for x in l.split('|')]
    if len(c) == 13 and re.match(r'20\d\d-', c[1]): e = c[7].split(', '); O.append(('peak 3', c[1] + ' ' + c[2], c[9], 'SDSS' if c[9] == '645' else 'Pan-STARRS', '', '', c[5], c[6], e[0], e[1], c[4], 'threshold' if c[1] == '2011-03-25' else 'holds'))
OFF = {('s17', '2020-11-11'), ('p4', '2024-11-12'), ('peak3', '2020-04-19')}     # S/N holds in the second code, but the brightness is 2.3 to 2.7 sigma off there
SECOND = {('s17', '2020-10-23'): 6.7, ('s17', '2020-11-11'): 5.6, ('s17', '2021-09-16'): 5.2, ('s17', '2023-12-04'): 5.5, ('p4', '2023-09-22'): 4.3, ('p4', '2024-10-25'): 5.9, ('p4', '2024-11-12'): 5.8, ('peak3', '2020-04-19'): 7.9, ('peak3', '2020-05-18'): 7.2, ('peak3', '2021-04-05'): 7.2, ('peak3', '2021-04-18'): 5.8, ('peak3', '2020-01-04'): 5.4, ('peak3', '2026-04-12'): 5.2, ('peak3', '2021-06-01'): 4.6}     # best S/N in the circle, independent code (check_css/CHECK.md); the last three at the exact place, no circle (ROUND6.md)
import os
for n, nm in (('s17', 'S17 object'), ('p4', 'peak 4'), ('peak3', 'peak 3')):
    if not os.path.exists(R + f'archive/{n}_css_positions.json'): continue
    for p in json.load(open(R + f'archive/{n}_css_positions.json')):
        v = SECOND.get((n, p['utc'][:10])); O.append((nm, p['utc'][:21], p['site'], 'Mt Lemmon', 'no filter', len(p['images']), f"{p['ra']:.6f}", f"{p['dec']:+.6f}", f"{p['sig'][0]:.2f}", f"{p['sig'][1]:.2f}", f"{p['snr']:.1f}", 'one code' if v is None else 'threshold' if v < 5 else 'holds, brightness off' if (n, p['utc'][:10]) in OFF else 'holds'))
    if os.path.exists(R + f'archive/{n}_bok_positions.json'):
        for b in json.load(open(R + f'archive/{n}_bok_positions.json')):
            one = all(p['sn'] >= 5 for p in b['singles'])     # single images where each of them reaches 5, else the stack of the night
            for p in (b['singles'] if one else [dict(utc=b['utc'], ra=b['ra'], dec=b['dec'], sig=b['sig'][0], sn=b['snr'])]): O.append((nm, p['utc'][:21], 'V00', 'Bok', 'no filter', 1 if one else len(b['singles']), f"{p['ra']:.6f}", f"{p['dec']:+.6f}", f"{p['sig']:.2f}", f"{p['sig']:.2f}", f"{p['sn']:.1f}", 'holds (changed rule)'))
OR = dict((nm, i) for i, nm in enumerate(dict.fromkeys(o[0] for o in O))); O.sort(key=lambda o: (OR[o[0]], o[1]))
with open(R + 'archive/single_nights_all.csv', 'w') as f: w = csv.writer(f); w.writerow('object,middle_utc,station,camera,filter,images,ra_deg,dec_deg,err_e_arcsec,err_n_arcsec,snr,grade'.split(',')); w.writerows(O)
last = ''
for r in O:
    if r[0] != last: print(f'\n### {r[0]}\n\n| Middle (UTC) | Station | Camera | RA (deg) | Dec (deg) | Error E, N (") | S/N | Grade |\n|---|---|---|---|---|---|---|---|'); last = r[0]
    print(f'| {r[1]} | {r[2]} | {r[3]} {r[4]}{", " + str(r[5]) + " images" if r[5] and r[5] > 1 else ""} | {r[6]} | {r[7]} | {r[8]}, {r[9]} | {r[10]} | {r[11]} |')
