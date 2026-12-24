import requests, time, json, sys
from astropy.coordinates import Angle
import astropy.units as u
Q = [('c1', '807', '2019-01-28_03:56:54', 154.56198, -16.49434), ('c1', '807', '2019-01-29_02:50:12', 154.52103, -16.49750), ('c1', '807', '2019-02-16_02:33:47', 153.70530, -16.49079), ('c1', '807', '2019-01-26_08:09:13', 154.63942, -16.48725),
     ('c2', '500', '2019-01-20_00:00:00', 95.7106, 0.5332), ('c2', '500', '2022-01-15_00:00:00', 0, 0), ('c2', '500', '2026-12-25_00:00:00', 106.4209, 4.4613)]
Q = [q for q in Q if q[3]]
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
json.dump(out, open('/root/work/rev2/sbid_%s.json' % ''.join(sys.argv[1:] or ['a']), 'w'))
