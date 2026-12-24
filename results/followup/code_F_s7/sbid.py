"""Session F: JPL Small-Body Identification API (read-only): known asteroids within 0.1 deg of a DECam place at the exposure time."""
import sys, json, time, requests
Q = dict(p1=[('2019-11-14_07:46:21', '07-53-41.31', '04-06-20.0'), ('2020-02-03_05:52:39', '07-48-14.59', '04-02-12.0'), ('2015-03-08_03:01:46', '07-23-15.88', '07-38-31.3')],
         p2=[('2020-02-03_05:58:34', '07-37-38.13', '04-54-42.9'), ('2020-03-17_03:18:54', '07-35-21.59', '05-06-44.4'), ('2016-03-03_02:49:22', '07-20-13.83', '07-54-31.9')])
out = {}
for pk, L in Q.items():
    for t, ra, de in L:
        for k in range(4):
            try:
                r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params={'sb-kind': 'a', 'mpc-code': '807', 'obs-time': t, 'fov-ra-center': ra, 'fov-dec-center': de, 'fov-ra-hwidth': '0.1', 'fov-dec-hwidth': '0.1', 'two-pass': 'true', 'suppress-first-pass': 'true'}, timeout=300, headers={'User-Agent': 'python-requests'}).json(); break
            except Exception as e: r = dict(error=str(e)[:100]); time.sleep(5)
        d = r.get('data_second_pass', r.get('error')); out[f'{pk} {t}'] = d; print(pk, t, 'objects in 0.2 x 0.2 deg:', d if not isinstance(d, list) else [(x[0], x[5], x[6]) for x in d], flush=True); json.dump(out, open('/home/user/w7/sbident.json', 'w'))
