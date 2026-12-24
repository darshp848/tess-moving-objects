"""JPL small-body identification around a peak. python tools/p/jpl_near.py FIELD MODE X Y   (geocentric; parallax of TESS is under 0.05 deg beyond 6 au)"""
import sys, requests, numpy as np, lite, third
from lite import link
t = third.track(sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))['line']; jd = (t['start'] + t['stop']) / 2; h = t['ra'] / 15; hm = lambda v: '%02d-%02d-%04.1f' % (int(v), int(v * 60 % 60), v * 3600 % 60); d = abs(t['dec']); sg = 'M' if t['dec'] < 0 else ''
from astropy.time import Time
q = {'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false', 'mpc-code': '500', 'obs-time': Time(round(jd, 1), format='jd').isot[:19].replace('T', '_'), 'fov-ra-center': hm(h), 'fov-dec-center': sg + hm(d), 'fov-ra-hwidth': '0.4', 'fov-dec-hwidth': '0.4'}
r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=100).json(); print(jd, round(t['ra'], 4), round(t['dec'], 4), 'motion arcsec/day', round(t['rate_ra'], 1), round(t['rate_dec'], 1)); f = r.get('fields_second', []); D = r.get('data_second_pass', []); print(r.get('n_second_pass', r.get('message', r.keys())), 'objects'); print(f)
for o in sorted(D, key=lambda o: abs(float(o[-2])) if len(o) > 7 else 0)[:12]: print(o)
