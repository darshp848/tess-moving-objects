"""JPL small-body identification at the predicted places (final orbit), 2 arcmin half-width box, asteroids and comets."""
import json, time, numpy as np, requests, eph
from astropy.time import Time
J = json.load(open('../../results/followup/peak4_orbit.json')); O = eph.Orbit(J['barycentric_icrf_state_au_auday'], J['epoch_jd_tdb'], 2458200, 2461500)
S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'; out = []
for ts in ('2019-12-11T06:00:00', '2021-12-01T08:00:00', '2024-11-11T09:00:00', '2026-12-24T06:00:00'):
    jd = np.array([Time(ts, scale='utc').jd]); tdb, ob = eph.observer(jd); ra, de, _ = O.seen(tdb, ob); ra, de = ra[0], de[0]
    h = ra / 15; rs = '%02d-%02d-%05.2f' % (int(h), int(h * 60 % 60), h * 3600 % 60); ds = '%02d-%02d-%04.1f' % (int(de), int(de * 60 % 60), de * 3600 % 60)
    for kind in ('a', 'c'):
        q = {'sb-kind': kind, 'mpc-code': 'I41', 'obs-time': ts.replace('T', '_'), 'fov-ra-center': rs, 'fov-dec-center': ds, 'fov-ra-hwidth': 0.0334, 'fov-dec-hwidth': 0.0334, 'two-pass': 'true', 'mag-required': 'false'}
        for i in range(4):
            try:
                r = S.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=(10, 120)); break
            except requests.RequestException as e: r = None; time.sleep(5)
        j = r.json() if r is not None and r.status_code == 200 else dict(error=None if r is None else r.status_code, text=None if r is None else r.text[:200])
        rec = dict(time=ts, ra=ra, dec=de, kind=kind, n_first_pass=j.get('n_first_pass'), n_second_pass=j.get('n_second_pass'), fields=j.get('fields_second'), found=j.get('data_second_pass'), error=j.get('error'), text=j.get('text'), signature=j.get('signature'), asked=time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()))
        out.append(rec); print(ts, kind, '%.5f %.5f' % (ra, de), rs, ds, {k: rec[k] for k in ('n_first_pass', 'n_second_pass', 'found', 'error', 'text')}, flush=True)
json.dump(out, open('jpl_ident.json', 'w'), indent=1)
