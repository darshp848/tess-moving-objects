"""Reviewer test 4: JPL small-body identification (asteroids and comets) in a box of 0.25 deg half-width around each ground place, seen from Cerro Tololo (W84).
sbident.py NO OBS.json [index ...]   One request at a time, generic client name."""
import sys, json, time, requests
from astropy.time import Time
from astropy.coordinates import Angle
import astropy.units as u, numpy as np
no = sys.argv[1]; obs = json.load(open(sys.argv[2])); idx = [int(i) for i in sys.argv[3:]] or range(len(obs))
for i in idx:
    m, ra, de = obs[i][:3]; t = Time(m, format='mjd').strftime('%Y-%m-%d_%H:%M:%S')
    r = Angle(ra, u.deg).to_string(unit=u.hour, sep='-', precision=2, pad=True); d = Angle(abs(de), u.deg).to_string(unit=u.deg, sep='-', precision=1, pad=True); d = ('M' if de < 0 else '') + d
    for kind in 'ac':
        for k in range(3):
            try:
                J = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params={'sb-kind': kind, 'mpc-code': 'W84', 'obs-time': t, 'fov-ra-center': r, 'fov-dec-center': d, 'fov-ra-hwidth': 0.25, 'fov-dec-hwidth': 0.25, 'two-pass': 'true', 'mag-required': 'false', 'req-elem': 'false'}, headers={'User-Agent': 'python-requests (research script)'}, timeout=400).json(); break
            except Exception as x: J = {'error': repr(x)[:100]}; time.sleep(3 * (k + 1))
        if 'error' in J or 'message' in J: print(no, t, kind, 'FAILED', str(J)[:200]); continue
        F = J.get('fields_second') or J.get('fields_first') or []; D = J.get('data_second_pass') or J.get('data_first_pass') or []
        print(no, t, 'kind', kind, 'place %.5f %.5f' % (ra, de), 'objects in box:', len(D))
        for row in D:
            o = dict(zip(F, row))
            try:
                a = Angle(o['Astrometric RA (hh:mm:ss)'].replace("'", '').replace('"', ''), u.hour).deg; b = Angle(o['Astrometric Dec (dd mm\'ss")'].replace("'", ' ').replace('"', ''), u.deg).deg; s = np.hypot((a - ra) * np.cos(np.radians(de)), b - de) * 3600
            except Exception: s = float('nan')
            if s < 1800: print('   %-28s dist %.0f arcsec' % (o.get('Object name'), s), {k: v for k, v in o.items() if 'mag' in k.lower() or 'rate' in k.lower()})
        time.sleep(1)
