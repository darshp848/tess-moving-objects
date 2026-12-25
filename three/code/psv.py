"""positions.json -> one ADES-like table per object for run_layup.py (stays in the work folder; it is not a report)."""
import json, os
J = json.load(open('../positions.json')); S = os.environ['S']; H = ['permID', 'provID', 'trkSub', 'mode', 'stn', 'obsTime', 'ra', 'dec', 'rmsRA', 'rmsDec', 'astCat']
for k in ('A33', 'A34', 'A35'): open(f'{S}/sp/{k}.psv', 'w').write('|'.join(H) + '\n' + ''.join('|'.join(['', '', k, 'CCD', p['stn'], p['utc_mid'][:23] + 'Z', f"{p['ra_deg']:.7f}", f"{p['dec_deg']:.7f}", str(p['rms_ra']), str(p['rms_dec']), 'Gaia3']) + '\n' for p in J[k]['positions']))
