"""Comets of the JPL database: nearest orbit planes to our three objects, and the comets with a plane within 1 deg. SkyBoT is tried once."""
import requests, numpy as np
r = requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params=dict(fields='full_name,q,e,i,om,w,tp', **{'sb-kind': 'c'}), timeout=50).json(); D = [(d[0].strip(), *map(float, d[1:6])) for d in r['data'] if all(d[1:6])]; p = np.radians(np.array([d[3:5] for d in D])); f = lambda i, N: np.array([np.sin(i) * np.sin(N), -np.sin(i) * np.cos(N), np.cos(i)]).T
print('comets', len(D))
for o, i, N in (('A2', 38.720, 218.552), ('A13', 19.108, 27.357), ('A14', 24.885, 25.605), ('TEST 29P', *[d[3:5] for d in D if d[0].startswith('29P')][0])):
    s = np.degrees(np.arccos(np.clip(f(p[:, 0], p[:, 1]) @ f(*np.radians([i, N])), -1, 1))); j = np.argsort(s)[:3]; print(o, [(D[k][0], round(float(s[k]), 2), 'q %.2f' % D[k][1]) for k in j])
try: print('SkyBoT', requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': '2458404.6458', '-ra': '8.389', '-dec': '22.408', '-rd': '0.2', '-mime': 'text', '-output': 'basic', '-observer': '500', '-from': 'python'}, timeout=20).text[:200])
except Exception as e: print('SkyBoT', type(e).__name__)
