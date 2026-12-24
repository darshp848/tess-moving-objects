"""Was one of our three objects seen before under another name? For every object of JPL's list with a > 5.5 au: run OUR orbit to the dates on
which THAT object was first and last seen, and compare the places then. This works for objects seen for a day or a few weeks, whose own orbits are
useless years later. Two-body orbits (ours about the barycentre), Earth and Sun from JPL Horizons. Controls: our orbit against measured places of
signal 3; places of a few short-arc objects against Horizons."""
import json, math, sys, time, urllib.parse, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); S = r'.'
get = lambda u: json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=50).read())
src = open(S + r'\exact_place.py', encoding='utf-8').read(); exec(src[src.index('def kepler'):src.index('u = lambda')].replace('mu)', 'MU)').replace('/ mu', '/ MU'), globals()); MU = .01720209895**2 * 1.0013418; GM = .01720209895**2; c = 173.144632674
def table(body):
    q = {'format': 'json', 'COMMAND': f"'{body}'", 'CENTER': "'500@0'", 'EPHEM_TYPE': "'VECTORS'", 'REF_PLANE': "'FRAME'", 'OUT_UNITS': "'AU-D'", 'VEC_TABLE': "'2'", 'CSV_FORMAT': "'YES'", 'START_TIME': "'1975-01-01'", 'STOP_TIME': "'2027-01-10'", 'STEP_SIZE': "'10d'", 'OBJ_DATA': "'NO'"}
    r = get('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q))['result']; return np.array([[float(v) for v in l.split(',')[:1] + l.split(',')[2:8]] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')])
TE, TS = table(399), table(10)
def at(T, t):                                                                 # cubic Hermite in a 10-day table
    k = min(max(int((t - T[0, 0]) // 10), 0), len(T) - 2); h = T[k + 1, 0] - T[k, 0]; x = (t - T[k, 0]) / h; a, b = T[k], T[k + 1]
    return (2 * x**3 - 3 * x * x + 1) * a[1:4] + (x**3 - 2 * x * x + x) * h * a[4:7] + (3 * x * x - 2 * x**3) * b[1:4] + (x**3 - x * x) * h * b[4:7]
J3 = json.load(open(S + r'\peak3_v2.json'))['orbit']; P4 = json.load(open(S + r'\peak4_orbit.json')); S17 = json.load(open(S + r'\s17_orbit2.json'))
OUR = {'signal 3': (np.array(J3['barycentric_icrf_state_au_auday']), J3['epoch_jd_tdb']), 'signal 4': (np.array(P4['barycentric_icrf_state_au_auday']), P4['epoch_jd_tdb']), 'Sector 17': (np.array(S17['state']), S17['epoch'])}
def see(f, t, ref):                                                           # f(t) = place relative to ref (Sun or barycentre); seen from the Earth's centre
    E = at(TE, t) - (at(TS, t) if ref == 'sun' else 0); lt = .15
    for _ in range(3): X = f(t - lt) - E; d = float(np.linalg.norm(X)); lt = d / c
    return X / d, d
ours = lambda n: (lambda t: kepler(OUR[n][0][:3], OUR[n][0][3:], t - OUR[n][1]))
ob = math.radians(23.4392911); RX = np.array([[1, 0, 0], [0, math.cos(ob), -math.sin(ob)], [0, math.sin(ob), math.cos(ob)]])
def helio(z):                                                                 # JPL elements -> function of time, heliocentric equatorial
    e, a, i, om, w, tp = [float(z[k]) for k in ('e', 'a', 'i', 'om', 'w', 'tp')]; i, om, w = map(math.radians, (i, om, w)); n = math.sqrt(GM / a**3); co, so, ci, si, cw, sw = math.cos(om), math.sin(om), math.cos(i), math.sin(i), math.cos(w), math.sin(w)
    P = np.array([co * cw - so * sw * ci, so * cw + co * sw * ci, sw * si]); Q = np.array([-co * sw - so * cw * ci, -so * sw + co * cw * ci, cw * si])
    def f(t):
        M = (n * (t - tp) + math.pi) % (2 * math.pi) - math.pi; E = M + e * math.sin(M)
        for _ in range(60):
            d = (E - e * math.sin(E) - M) / (1 - e * math.cos(E)); E -= d
            if abs(d) < 1e-12: break
        return RX @ (a * (math.cos(E) - e) * P + a * math.sqrt(1 - e * e) * math.sin(E) * Q)
    return f
sep = lambda a, b: math.degrees(2 * math.asin(min(1, np.linalg.norm(a - b) / 2)))
unit = lambda ra, de: np.array([math.cos(math.radians(de)) * math.cos(math.radians(ra)), math.cos(math.radians(de)) * math.sin(math.radians(ra)), math.sin(math.radians(de))])
jdof = lambda d: (np.datetime64(d) - np.datetime64('2000-01-01')).astype(float) + 2451545.0      # noon of that day
for t, ra, de in ((57828.292284, 194.7307108, 24.7093856), (60401.178543, 203.9334246, 20.7709538)):
    X, d = see(ours('signal 3'), t + 2400000.5 + .0008, 'bary'); print(f'control, signal 3 against its measured place: {sep(X, unit(ra, de)) * 3600:.1f} arcsec')
F = ['full_name', 'e', 'a', 'i', 'om', 'w', 'tp', 'epoch', 'data_arc', 'first_obs', 'last_obs', 'condition_code', 'H']
q = get('https://ssd-api.jpl.nasa.gov/sbdb_query.api?' + urllib.parse.urlencode({'fields': ','.join(F), 'sb-cdata': json.dumps({'AND': ['a|GT|5.5', 'e|LT|0.99']}), 'sb-kind': 'a'})); D = [dict(zip(F, r)) for r in q['data']]; print(len(D), 'objects;', round(time.time() - T0), 's')
R = {n: [] for n in OUR}; bad = 0; short = 0; cache = {}
for z in D:
    try: f = helio(z); days = sorted({z['first_obs'], z['last_obs']}); ts = [jdof(d) for d in days]
    except Exception: bad += 1; continue
    arc = float(z['data_arc'] or 0); short += arc < 400
    for d, t in zip(days, ts):
        if not TE[0, 0] < t < TE[-1, 0]: continue
        X, r = see(f, t, 'sun')
        for n in OUR:
            if (n, t) not in cache: cache[n, t] = see(ours(n), t, 'bary')
            Y, y = cache[n, t]; R[n].append((sep(X, Y), z['full_name'].strip(), d, round(r, 1), round(y, 1), int(arc), z['condition_code'], z['H']))
print('objects without usable dates or orbit:', bad, '; seen for less than 400 days:', short, ';', round(time.time() - T0), 's')
for n in OUR:
    print(n, '- nearest places on the dates those objects were seen:'); seen = set()
    for x in sorted(R[n]):
        if x[1] in seen: continue
        seen.add(x[1]); print(f'    {x[0]:6.2f} deg  {x[1]:28s} on {x[2]}  its distance {x[3]} au, ours {x[4]} au; seen for {x[5]} days, U {x[6]}, H {x[7]}')
        if len(seen) == 7: break
for nm in ('2005 EK298',):
    for n in OUR: print(nm, n, [(round(x[0], 1), x[2], x[3], x[4]) for x in R[n] if nm in x[1]])
sh = [z for z in D if z['data_arc'] and float(z['data_arc']) < 60 and z['first_obs'] > '1998'][::97][:4]
for z in sh:
    t = jdof(z['first_obs']); X, r = see(helio(z), t, 'sun'); des = z['full_name'].strip().strip('()').split('(')[-1].strip(') ')
    try:
        g = get('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode({'format': 'json', 'COMMAND': f"'DES={des};'", 'CENTER': "'500@399'", 'EPHEM_TYPE': "'OBSERVER'", 'TLIST': f"'{t:.4f}'", 'QUANTITIES': "'1'", 'ANG_FORMAT': "'DEG'", 'CSV_FORMAT': "'YES'", 'OBJ_DATA': "'NO'"}))['result']; l = g.split('$$SOE')[1].split('$$EOE')[0].strip().split(','); print('control', des, z['first_obs'], f'{sep(X, unit(float(l[3]), float(l[4]))) * 3600:.0f} arcsec from Horizons')
    except Exception as e: print('control', des, 'not done:', type(e).__name__)
print('seconds', round(time.time() - T0))
