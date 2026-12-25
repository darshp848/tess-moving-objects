"""positions (json list) -> ADES-like file -> splits.py, layup, group rule.  fits.py POSITIONS.json TAG   writes S/fit/TAG.{psv,s.json,l.json,g.json} """
import os, sys, json, subprocess
S = os.environ['S']; H = os.path.dirname(os.path.abspath(__file__)); D = S + '/fit'; os.makedirs(D, exist_ok=True); P = json.load(open(sys.argv[1])); t = f'{D}/{sys.argv[2]}'
C = ['permID', 'provID', 'trkSub', 'obsSubID', 'mode', 'stn', 'obsTime', 'ra', 'dec', 'rmsRA', 'rmsDec', 'astCat', 'mag', 'rmsMag', 'band']
open(t + '.psv', 'w').write('|'.join(C) + '\n' + ''.join('|'.join(['', '', 'A36', p['image'], 'CCD', p['stn'], p['utc_mid'].rstrip('Z')[:23] + 'Z', f"{p['ra_deg']:.7f}", f"{p['dec_deg']:.7f}", str(p['rms_ra']), str(p['rms_dec']), 'Gaia3', '', '', '']) + '\n' for p in sorted(P, key=lambda p: p['utc_mid'])))
r = lambda py, *a: subprocess.run([py, *a], capture_output=True, text=True, timeout=500); e = r(sys.executable, H + '/run_splits.py', t + '.psv', t + '.s.json'); print(e.stdout[-700:], e.stderr[-600:])
ep = json.load(open(t + '.s.json'))['epoch_jd_tdb']; env = r(S + '/lay/bin/python', H + '/run_layup.py', t + '.psv', t + '.l.json', str(ep), 'cartesian', t + '.s.json'); print(env.stdout[-700:], env.stderr[-600:] if not env.stdout else '')
e = r(sys.executable, H + '/shift10.py', H, t + '.psv', t + '.s.json', t + '.g.json'); print(e.stdout[-1500:], e.stderr[-600:])
