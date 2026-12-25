"""JPL sb_ident (asteroids and comets) on the path of C28 = DSO0004, 0.1 deg around. jpl_c28.py KNOWNDIR"""
import sys; from cloudfit import *; import urllib.request, urllib.parse
from tight import orbit_of, where, dt, UT
o = orbit_of('C28', 'A36'); out = []
for d in ('2019-02-14T03:24:12', '2020-02-01T07:46:00', '2021-01-23T03:31:30', '2023-03-01T06:00:00', '2025-02-01T06:00:00', '2026-12-15T10:00:00'):
    x = dt.datetime.fromisoformat(d); j = x.toordinal() + 1721424.5 + (x.hour + x.minute / 60 + x.second / 3600) / 24 + UT; c, u = where(o, np.array([j]), A.site(np.array([j]), '807')); ra, de = float(np.degrees(np.arctan2(c[0, 1], c[0, 0])) % 360), float(np.degrees(np.arcsin(c[0, 2]))); g = lambda v: '%s%02d-%02d-%05.2f' % ('M' if v < 0 else '', int(abs(v)), int(abs(v) * 60 % 60), abs(v) * 3600 % 60); h = ra / 15
    q = {'mpc-code': '807', 'obs-time': d.replace('T', '_'), 'fov-ra-center': '%02d-%02d-%05.2f' % (int(h), int(h * 60 % 60), h * 3600 % 60), 'fov-dec-center': g(de), 'fov-ra-hwidth': round(.1 / np.cos(np.radians(de)), 4), 'fov-dec-hwidth': .1, 'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false'}; r = None
    for k in range(3):
        try: r = json.load(urllib.request.urlopen(urllib.request.Request('https://ssd-api.jpl.nasa.gov/sb_ident.api?' + urllib.parse.urlencode(q), headers={'User-Agent': 'python-urllib'}), timeout=200)); break
        except Exception as e: err = repr(e)[:100]; time.sleep(5)
    L = [] if r is None else [(v[0], 'off %s"' % v[5], 'V ' + str(v[6])) for v in sorted(r.get('data_second_pass', []), key=lambda v: float(v[5]))[:4]]; out.append((d, round(ra, 4), round(de, 4), L if r is not None else err)); print(out[-1], flush=True)
json.dump(out, open(D / 'jpl_c28.json', 'w'))
