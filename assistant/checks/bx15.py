"""2019 BX15 against signal 4: orbit, uncertainty, and places from JPL Horizons against ours from 2013 to 2026."""
import sys
src = open(r'.\short_arc.py', encoding='utf-8').read(); exec(src[:src.index("F = ['full_name'")])
print('ours', {k: round(v, 3) for k, v in P4['elements'].items()})
o = get('https://ssd-api.jpl.nasa.gov/sbdb.api?' + urllib.parse.urlencode({'des': '2019 BX15', 'phys-par': '1'}))['orbit']
print('2019 BX15', {e['name']: (e['value'], e['sigma']) for e in o['elements'] if e['name'] in ('a', 'e', 'i', 'q', 'om', 'w')}, 'U', o['condition_code'], 'arc', o['data_arc'], 'first', o['first_obs'], 'last', o['last_obs'], 'n', o['n_obs_used'])
D = ['2013-01-15', '2016-01-15', '2018-12-01', '2019-02-15', '2020-01-10', '2022-12-10', '2024-01-15', '2026-02-15']; jd = [jdof(d) for d in D]
g = get('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode({'format': 'json', 'COMMAND': "'DES=2019 BX15;'", 'CENTER': "'500@399'", 'EPHEM_TYPE': "'OBSERVER'", 'TLIST': "'" + ','.join(f'{j:.3f}' for j in jd) + "'", 'QUANTITIES': "'1,3,9,20,36'", 'ANG_FORMAT': "'DEG'", 'CSV_FORMAT': "'YES'", 'OBJ_DATA': "'NO'"}))['result']
for d, j, l in zip(D, jd, g.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')):
    l = [x.strip() for x in l.split(',')]; X, r = see(ours('signal 4'), j, 'bary'); print(d, f'apart {sep(X, unit(float(l[3]), float(l[4]))):.3f} deg; BX15 at {l[3]} {l[4]}, V {l[7]}, {float(l[9]):.1f} au from Earth, error {l[11]} x {l[12]} arcsec; ours {r:.1f} au')
