"""JPL sb_ident: all objects within 3' of the measured or predicted place at the time; third call is a control on 2011 QY100."""
import requests, time
for n, t, ra, de in (('1 Nov 2018', '2018-11-01_06:10:08', '04-56-22.03', 'M03-32-49.9'), ('9 Oct 2019', '2019-10-09_08:58:50', '05-08-07.00', 'M00-41-46.8'), ('15 Sep 2019', '2019-09-15_08:51:19', '05-08-49.35', 'M00-23-39.9')):
    for k in range(3):
        try: j = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params={'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false', 'mpc-code': 'W84', 'obs-time': t, 'fov-ra-center': ra, 'fov-dec-center': de, 'fov-ra-hwidth': '0.05', 'fov-dec-hwidth': '0.05'}, timeout=(10, 45)).json(); break
        except Exception as e: j = str(e)[:80]
    if isinstance(j, str): print(n, 'no answer', j, flush=True); continue
    print(n, {k: v for k, v in j.items() if k not in ('signature', 'summary')}, flush=True)
