"""(a) the orbits' geocentric places against the TESS places given by the lead; (b) how many unlinked observations lie within 5 and 10 deg in the windows (is the file empty there?);
(c) JPL small-body database by elements (a 20-30, q 10-14, i 24-32) and Horizons places at the sector dates."""
import json, gzip, numpy as np, requests, eph, time
from astropy.time import Time
ORB = json.load(open('../tess_orbits.json')); out = {}
G = dict(S1=[('2018-07-25T19:30', 330.2579, -40.3450), ('2018-08-08T18:00', 329.4109, -40.7916), ('2018-08-17T19:30', 328.8121, -41.0207)], S29=[('2020-08-26T17:39', 354.0596, -35.2861), ('2020-09-08T20:12', 353.2955, -35.6046), ('2020-09-21T17:39', 352.4972, -35.8047)])
for key, L in G.items():
    for ok in (key, 'S1+S29'):
        o = ORB[ok]; O = eph.Orbit(o['state'], o['epoch_jd_tdb'], 2458300, 2459200); rows = []
        for ts, ra, de in L:
            jd = np.array([Time(ts + ':00', scale='utc').jd]); tdb, ob = eph.observer(jd, None); r, d, rho = O.seen(tdb, ob); e, n = eph.off(r, d, ra, de); rows.append((ts, round(float(r[0]), 4), round(float(d[0]), 4), round(float(e[0]), 1), round(float(n[0]), 1), round(float(rho[0]), 2)))
        out[f'{key} places from orbit {ok} (geocentre) minus TESS place, arcsec'] = rows; print(key, 'orbit', ok, rows)
S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'
q = {'fields': 'pdes,full_name,a,e,i,q,H,condition_code,first_obs,last_obs', 'sb-cdata': json.dumps({'AND': ['a|RG|20|30', 'q|RG|10|14', 'i|RG|24|32']})}
r = S.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params=q, timeout=(10, 90)); J = r.json(); print('JPL SBDB objects with a 20-30, q 10-14, i 24-32:', J.get('count')); res = []
for row in J.get('data', []):
    rec = dict(zip(J['fields'], row)); rec['sep_deg'] = {}
    for key, L in G.items():
        ts, ra, de = L[1]; qq = dict(format='text', COMMAND=f"'{row[0]};'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'500'", TLIST="'%.5f'" % Time(ts + ':00', scale='utc').jd, QUANTITIES="'1,9'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'")
        try:
            t = S.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=qq, timeout=(10, 60)).text; c = t.split('$$SOE')[1].split('$$EOE')[0].strip().split(','); a, d = float(c[3]), float(c[4])
            sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(d)) * np.sin(np.radians(de)) + np.cos(np.radians(d)) * np.cos(np.radians(de)) * np.cos(np.radians(a - ra)), -1, 1))); rec['sep_deg'][key] = round(float(sep), 2); rec.setdefault('V', {})[key] = c[5].strip()
        except Exception as e: rec['sep_deg'][key] = None
    res.append(rec); print(rec)
out['jpl_sbdb'] = dict(asked=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), constraint='a 20-30 au, q 10-14 au, i 24-32 deg', count=J.get('count'), objects=res, within_2_deg=[r for r in res if any(v is not None and v < 2 for v in r['sep_deg'].values())])
json.dump(out, open('check_and_jpl.json', 'w'), indent=1); print('within 2 deg of a track at mid-sector:', [(r['full_name'].strip(), r['sep_deg']) for r in out['jpl_sbdb']['within_2_deg']])
