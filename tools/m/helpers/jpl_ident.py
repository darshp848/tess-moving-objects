"""JPL small-body identification around a track position as seen from TESS (code C57). ident.py RA DEC BTJD [halfwidth_deg]"""
import sys, requests
from astropy.time import Time
from astropy.coordinates import SkyCoord
import astropy.units as u
ra, de, bt = map(float, sys.argv[1:4]); hw = float(sys.argv[4]) if len(sys.argv) > 4 else .5
t = Time(2457000 + bt, format='jd', scale='tdb').utc; c = SkyCoord(ra, de, unit='deg')
f = lambda a, s: (('M' if a < 0 else '') + '%02d-%02d-%02d' % s)
h = c.ra.hms; d = c.dec.signed_dms
R = f(1, (h.h, h.m, h.s)); D = f(d.sign, (d.d, d.m, d.s))
for kind in ('c', 'a'):
    p = {'sb-kind': kind, 'mpc-code': '500', 'obs-time': t.strftime('%Y-%m-%d_%H:%M:%S'), 'fov-ra-center': R, 'fov-dec-center': D, 'fov-ra-hwidth': hw, 'fov-dec-hwidth': hw, 'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false', 'mag-required': 'true' if kind == 'a' else 'false'}
    if kind == 'a': p['vmag-lim'] = 23.5
    r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=p, timeout=100); j = r.json() if r.ok else {'error': r.text[:300]}
    F = j.get('fields_second', []); print(kind, r.status_code, j.get('n_second_pass'), j.get('error', j.get('message', '')), F)
    for x in j.get('data_second_pass', [])[:4000]:
        try: q = float(x[F.index('RA rate ("/h)')]), float(x[F.index('Dec rate ("/h)')])
        except Exception: q = (0, 0)
        if kind == 'c' or (abs(q[0]) < 22 and abs(q[1]) < 22): print('  ', x)
