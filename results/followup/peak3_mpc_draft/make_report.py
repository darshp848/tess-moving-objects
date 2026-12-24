"""Draft of the data file for the Minor Planet Center (nothing is sent). Positions from the cloud run's file, times from NOIRLab's archive.
Draft 3, checked against the MPC's pages and the submission schema on 24 December 2026:
- the owner's name is the first argument and is never stored in the repository; no email in this file (the MPC may publish it as it is);
- "TNO" is chosen under "Unusual object?" on the web form, so the words "NEW TNO" stand nowhere in the file;
- note Z left out: the MPC restricts it to F51, F52, G96, I41 and 703, and this is W84;
- plain g, r, i, z are retired bands. Magnitudes go in only when the final file gives `band_code` (Pg, Pr, Pi, Pz, measured against Pan-STARRS);
- the observers section is optional and three headers give no initials, so it is left out; proposal and exposure number are in the remarks;
- comment lines hold at most 100 characters; an empty permID column comes first, as in the official samples."""
import json, os, sys
from datetime import datetime, timedelta
S = os.path.dirname(os.path.abspath(__file__)); src = next(p for p in ('peak3_final.json', 'peak3_v2.json') if os.path.exists(S + '/' + p))
J = json.load(open(S + '/' + src)); I = json.load(open(S + '/decam_ids.json')); me = sys.argv[1] if len(sys.argv) > 1 else '[FIRST INITIAL. LAST NAME]'
W = sorted((o for o in J['observations'] if o['obscode'] == 'W84'), key=lambda o: o['mjd_mid_utc']); f = lambda s: datetime.fromisoformat(s.replace('Z', '')); rows = []; worst = 0
nights = [o['utc_mid'][:10] for o in W]; single = sum(nights.count(n) == 1 for n in set(nights))
for o in W:
    t = f(I[o['image']]['dateobs_center']); worst = max(worst, abs((t - f(o['utc_mid'])).total_seconds())); s = (t + timedelta(microseconds=500)).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
    er, ed = (o['sigma_ra_cosdec_arcsec'], o['sigma_dec_arcsec']) if 'sigma_dec_arcsec' in o else [max(o['sigma_arcsec'], .10 if '210220' in o['image'] else 0)] * 2
    ph = f"{o['mag']:.2f}|{o['mag_err']:.2f}|{o['band_code']}" if o.get('band_code') else '||'; cat = 'Gaia3' if 'Gaia DR3' in J.get('frame', '') else 'Gaia3E'
    rows.append(f"|TMO0003|{o['image']}|CCD|W84|{s}|{o['ra_deg']:.7f}|{o['dec_deg']:+.7f}|{er:.3f}|{ed:.3f}|{cat}|{ph}|{o['exptime_s']:.0f}|{I[o['image']]['proposal']} expnum {int(I[o['image']]['original_filename'][-16:-8])}")
C = [f'Archival DECam images, NOIRLab Astro Data Archive, {len(set(nights))} nights, {nights[0][:4]} to {nights[-1][:4]}.', 'One orbit fits all positions. Times are mid-exposure.', 'First seen in TESS images (Sectors 23 and 50).',
     f'{single} nights have a single position: these are archival images and cannot be repeated.', 'Search, measurements and checks were done with AI tools (Claude).']
assert max(map(len, C)) <= 100
psv = '\n'.join(['# version=2022', '# observatory', '! mpcCode W84', '! name Cerro Tololo-DECam', '# submitter', '! name ' + me, '# measurers', '! name ' + me, '# telescope', '! name Blanco 4m', '! design Reflector', '! aperture 4.0',
                 '! detector CCD', '! pixelScale 0.263', '# comment', *('! line ' + c for c in C), 'permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|exp|remarks', *rows]) + '\n'
assert all(r.count('|') == 15 for r in rows)
open(S + '/signal3_mpc_draft.psv', 'w', encoding='utf-8', newline='\n').write(psv); print(psv); print(src, len(rows), 'positions; single nights', single, '; largest time difference between cloud file and archive:', round(worst, 3), 's')
