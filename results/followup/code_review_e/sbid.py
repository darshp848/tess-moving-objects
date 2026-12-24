import requests, time, json, sys
from astropy.coordinates import Angle
import astropy.units as u
Q = [('p1', '807', '2018-07-13_03:58:51', 290.010837, -38.829492), ('p1', '807', '2019-10-05_01:53:09', 291.303485, -38.660053), ('p1', '807', '2023-06-17_06:46:36', 304.483469, -38.045210),
     ('p2', '807', '2019-05-17_07:35:38', 293.504569, -38.945157), ('p2', '807', '2019-10-05_01:38:49', 290.295685, -39.042685), ('p2', '807', '2021-09-21_02:35:08', 296.307832, -38.330837),
     ('p3', '807', '2019-06-01_07:43:37', 289.283923, -39.355756), ('p3', '807', '2019-06-07_07:57:18', 289.127914, -39.420210), ('p3', '807', '2019-07-31_02:31:37', 287.364351, -39.747070),
     ('z2', '500', '2019-01-20_00:00:00', 113.6910, 5.5992), ('z2', '500', '2025-01-28_00:00:00', 119.4300, 1.2193), ('z2', '500', '2026-12-25_00:00:00', 122.0590, -0.3017)]
S = requests.Session(); S.headers['User-Agent'] = 'astro-review-client'; out = []
for k, code, t, ra, de in Q:
    a = Angle(ra, u.deg).to_string(unit=u.hour, sep='-', precision=2, pad=True); d = Angle(de, u.deg).to_string(unit=u.deg, sep='-', precision=1, pad=True, alwayssign=False); d = d.replace('-', 'M', 1) if de < 0 else d
    for kind in (sys.argv[1:] or ['a']):
        p = {'sb-kind': kind, 'mpc-code': code, 'obs-time': t, 'fov-ra-center': a, 'fov-dec-center': d, 'fov-ra-hwidth': 0.1, 'fov-dec-hwidth': 0.1, 'two-pass': 'true', 'mag-required': 'false', 'req-elem': 'false'}
        for n in range(4):
            try:
                r = S.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=p, timeout=(10, 120)); j = r.json(); break
            except Exception as e: j = {'error': str(e)[:80]}; time.sleep(5 * (n + 1))
        rows = j.get('n_second_pass', j.get('n_first_pass')); L = [(x[0], x[1], x[2], x[3], x[4], x[5], x[6]) for x in j.get('data_second_pass', [])] if 'data_second_pass' in j else j.get('error', j.get('message', ''))
        print(k, code, t, kind, 'RA', a, 'Dec', d, 'n', rows, L, flush=True); out.append((k, t, kind, rows, L))
json.dump(out, open('/root/work/rev/sbid_%s.json' % ''.join(sys.argv[1:] or ['a']), 'w'))
