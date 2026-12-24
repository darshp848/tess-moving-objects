"""Draft of the data file for the Minor Planet Center (nothing is sent). Positions from the cloud run's corrected file, times from
NOIRLab's archive. The owner's name is given as the first argument and is never stored in the repository. No email goes in this file:
the MPC asks for that, because it may publish the file as it is. "NEW TNO" belongs in the subject field of the web form, not here."""
import json, os, sys
from datetime import datetime, timedelta
S = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(S + '/peak3_v2.json')); I = json.load(open(S + '/decam_ids.json')); N = json.load(open(S + '/decam_names.json')) if os.path.exists(S + '/decam_names.json') else {}
W = sorted((o for o in J['observations'] if o['obscode'] == 'W84'), key=lambda o: o['mjd_mid_utc']); f = lambda s: datetime.fromisoformat(s.replace('Z', '')); me = sys.argv[1] if len(sys.argv) > 1 else '[FIRST INITIAL. LAST NAME]'
rows = []; worst = 0
for o in W:
    t = f(I[o['image']]['dateobs_center']); worst = max(worst, abs((t - f(o['utc_mid'])).total_seconds())); s = (t + timedelta(microseconds=500)).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'; e = max(o['sigma_arcsec'], .10 if '210220' in o['image'] else 0)
    rows.append(f"TMO0003|{o['image']}|CCD|W84|{s}|{o['ra_deg']:.6f}|{o['dec_deg']:+.6f}|{e:.2f}|{e:.2f}|Gaia3E|{o['mag']:.2f}|{o['mag_err']:.2f}|{o['filter']}|{o['exptime_s']:.0f}|Z|{I[o['image']]['proposal']} expnum {int(I[o['image']]['original_filename'][-16:-8])}")
psv = '\n'.join(['# version=2022', '# observatory', '! mpcCode W84', '! name Cerro Tololo-DECam', '# submitter', '! name ' + me, '# observers', '! name [observers of the 11 images, from their headers]', '# measurers', '! name ' + me,
                 '# telescope', '! name Blanco 4m', '! design Reflector', '! aperture 4.0', '! detector CCD', '! pixelScale 0.263', '# comment', '! line Archival DECam images from the NOIRLab Astro Data Archive, 8 nights, 2017 to 2024.',
                 '! line One orbit fits all positions. Times are mid-exposure. First seen in TESS images (Sectors 23 and 50).', '! line Five nights have a single position: these are archival images and cannot be repeated.',
                 '! line Search, measurements and checks were done with AI tools (Claude).',
                 'trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|exp|notes|remarks', *rows]) + '\n'
open(S + '/signal3_mpc_draft.psv', 'w', encoding='utf-8', newline='\n').write(psv); print('\n'.join(psv.split('\n')[:24])); print(len(rows), 'positions; largest time difference between cloud file and archive:', round(worst, 3), 's; names from', len(N), 'headers')
