# known asteroids in the two images (JPL), to check time, position and depth of the test
import requests, json, numpy as np, sys; sys.path.insert(0, '.')
import archives as A
for k, t, ra, de in (('180922z', '2018-09-22_06:27:24', 23.73573, .79631), ('181019z', '2018-10-19_05:41:43', 21.08623, .27173)):
    hms = '%02d-%02d-%05.2f' % (int(ra / 15), int(ra * 4 % 60), ra * 240 % 60); dms = '%02d-%02d-%04.1f' % (int(de), int(de * 60 % 60), de * 3600 % 60)
    C = json.load(open(f'../cand_{k}.json')); 
    for kind in ('a', 'c'):
        r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params={'sb-kind': kind, 'mpc-code': '807', 'obs-time': t, 'fov-ra-center': hms, 'fov-dec-center': dms, 'fov-ra-hwidth': '0.12', 'fov-dec-hwidth': '0.12', 'two-pass': 'true', 'suppress-first-pass': 'true'}, timeout=(10, 300)).json()
        for x in r.get('data_second_pass', []):
            h, m, s = map(float, x[1].split(':')); a = 15 * (h + m / 60 + s / 3600); sg = -1 if x[2][0] == '-' else 1; d, r_ = x[2][1:].split(' '); mi, se = r_.replace('"', '').split("'"); b = sg * (float(d) + float(mi) / 60 + float(se) / 3600)
            E, N = (a - ra) * 3600 * np.cos(np.radians(de)), (b - de) * 3600; q = [(round(float(np.hypot(c['E'] - E, c['N'] - N)), 1), round(c['sn'], 1), round(c['width'], 2)) for c in C['cands'] if c['tr'] and np.hypot(c['E'] - E, c['N'] - N) < 12]
            print(k, x[0], 'V', x[6], 'rate"/h', x[7], x[8], 'E,N', round(E, 1), round(N, 1), 'transients within 12":', q)
