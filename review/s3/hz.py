"""Own helper for JPL Horizons (review session R). Ephemerides of a named object or of user-given osculating elements.
Generic client name, timeouts, backoff; callers keep to at most 4 parallel requests."""
import requests, time, re, hashlib, json, os
URL = 'https://ssd.jpl.nasa.gov/api/horizons.api'
UA = {'User-Agent': 'research-client/1.0'}
CACHE = '/home/user/work-r/s3/hzcache'; os.makedirs(CACHE, exist_ok=True)

def call(params):
    key = hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest(); fn = f'{CACHE}/{key}.txt'
    if os.path.exists(fn): return open(fn).read()
    for k in range(5):
        try:
            r = requests.get(URL, params=params, headers=UA, timeout=90)
            if r.status_code == 200 and '$$SOE' in r.text:
                open(fn, 'w').write(r.text); return r.text
            if r.status_code == 200: raise RuntimeError(r.text[-1500:])
        except requests.RequestException as e: err = e
        time.sleep(3 * 2**k)
    raise RuntimeError('Horizons gave no answer')

def obs(cmd_or_el, center, jd_ut, quantities='1'):
    """Astrometric ICRF RA, Dec (deg) at the listed JD (UT). cmd_or_el: a COMMAND string, or dict of elements
    (EPOCH JD TDB, EC, QR au, TP JD TDB, OM, W, IN deg; heliocentric ecliptic J2000)."""
    p = dict(format='text', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER=f"'{center}'", QUANTITIES=f"'{quantities}'", ANG_FORMAT='DEG',
             EXTRA_PREC='YES', CSV_FORMAT='YES', TLIST="'" + ' '.join('%.8f' % t for t in jd_ut) + "'", TLIST_TYPE='JD', TIME_TYPE='UT', OBJ_DATA='NO', CAL_FORMAT='JD')
    if isinstance(cmd_or_el, dict):
        e = cmd_or_el; p.update(COMMAND="';'", OBJECT="'trial'", ECLIP='J2000', EPOCH='%.6f' % e['EPOCH'], EC='%.12f' % e['EC'], QR='%.11f' % e['QR'], TP='%.7f' % e['TP'], OM='%.9f' % e['OM'], W='%.9f' % e['W'], IN='%.9f' % e['IN'])
    else: p['COMMAND'] = f"'{cmd_or_el}'"
    t = call(p); body = t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n'); out = []
    for l in body:
        v = [x.strip() for x in l.split(',')]; out.append((float(v[0]), float(v[3]), float(v[4])) + tuple(float(x) for x in v[5:] if re.match(r'^-?[\d.]+(E[+-]?\d+)?$', x)))
    return out

def vectors(cmd, center, jd_tdb):
    p = dict(format='text', MAKE_EPHEM='YES', EPHEM_TYPE='VECTORS', CENTER=f"'{center}'", COMMAND=f"'{cmd}'", TLIST="'" + ' '.join('%.8f' % t for t in jd_tdb) + "'", TLIST_TYPE='JD',
             REF_PLANE='FRAME', VEC_TABLE='2', CSV_FORMAT='YES', OBJ_DATA='NO', OUT_UNITS='AU-D')
    t = call(p); body = t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')
    return [[float(x) for x in l.split(',')[2:8]] for l in body]
