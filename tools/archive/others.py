"""Lists of other open archives along the path (no pixels): LCO, ESO, Gemini, Keck, MAST (Hubble, JWST, GALEX, Swift), Spitzer. python others.py s17|p4 OUT.json"""
import sys, json, time, requests, numpy as np, eph, collections
from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor, as_completed
nm, out = sys.argv[1:3]; o = json.load(open('../../results/archive/' + dict(s17='s17_orbit7.json', p4='peak4_orbit3.json')[nm])); t0, t1 = 2451545., 2461399.; F = eph.integrate(np.array(o['state']), o['epoch'], t0 - 5, t1 + 5)
def at(jd): r, d = (np.ravel(v) for v in eph.sky(F, np.atleast_1d(jd), 'I41')); return r, d
G = np.arange(t0, t1, 5.); r, d = at(G); H = {'User-Agent': 'python-requests'}; res = {}
def q(u, p=None, post=False, to=60):
    for k in range(3):
        try:
            z = requests.post(u, data=p, timeout=to, headers=H) if post else requests.get(u, params=p, timeout=to, headers=H)
            if z.status_code < 500: return z
            e = 'HTTP %d' % z.status_code
        except requests.RequestException as x: e = type(x).__name__
        time.sleep(2 * k + 1)
    return e
# path in pieces of up to 1.5 degrees
P = []; i = 0
while i < len(G):
    j = i
    while j + 1 < len(G) and np.hypot((r[j + 1] - r[i]) * np.cos(np.radians(d[i])), d[j + 1] - d[i]) < 1.5: j += 1
    P.append((i, j)); i = j + 1
def box(a, b): s = slice(a, b + 1); return r[s].min(), r[s].max(), d[s].min(), d[s].max(), G[a] - 3, G[b] + 8
def eso(a):
    x = box(*a); iso = lambda v: Time(v, format='jd').isot[:19]; c = ((x[0] + x[1]) / 2, (x[2] + x[3]) / 2); w = max((x[1] - x[0]) / 2 * np.cos(np.radians(c[1])), (x[3] - x[2]) / 2) + .8
    s = f"select dp_id,instrument,exp_start,exposure,filter_path,ra,dec,object,dp_type from dbo.raw where dp_cat='SCIENCE' and dp_tech like '%IMAGE%' and exp_start between '{iso(x[4])}' and '{iso(x[5])}' and ra between {x[0]-.9:.4f} and {x[1]+.9:.4f} and dec between {x[2]-.8:.4f} and {x[3]+.8:.4f}"; z = q('https://archive.eso.org/tap_obs/sync', dict(REQUEST='doQuery', LANG='ADQL', FORMAT='json', MAXREC=5000, QUERY=s), True); return [] if isinstance(z, str) or z.status_code != 200 else [dict(name=v[0], inst=v[1], jd=Time(v[2].rstrip('Z')).jd + (v[3] or 0) / 172800, exp=v[3], filt=v[4], ra=v[5], dec=v[6], obj=v[7]) for v in z.json()['data']], (z if isinstance(z, str) else z.status_code)
def mast(a):
    x = box(*a); c = ((x[0] + x[1]) / 2, (x[2] + x[3]) / 2); w = max((x[1] - x[0]) / 2 * np.cos(np.radians(c[1])), (x[3] - x[2]) / 2) + .3; body = dict(service='Mast.Caom.Filtered.Position', format='json', params=dict(columns='obs_collection,instrument_name,obs_id,t_min,t_max,t_exptime,filters,s_ra,s_dec,dataproduct_type,dataRights', filters=[dict(paramName='dataproduct_type', values=['image']), dict(paramName='obs_collection', values=['HST', 'JWST', 'GALEX', 'SWIFT', 'HLA']), dict(paramName='t_min', values=[dict(min=x[4] - 2400000.5, max=x[5] - 2400000.5)])], position=f'{c[0]:.4f}, {c[1]:.4f}, {w:.3f}'))
    z = q('https://mast.stsci.edu/api/v0/invoke', dict(request=json.dumps(body)), True); return [] if isinstance(z, str) or z.status_code != 200 else [dict(name=v['obs_id'], inst=v['obs_collection'] + ' ' + str(v['instrument_name']), jd=(v['t_min'] + (v['t_max'] or v['t_min'])) / 2 + 2400000.5, exp=v['t_exptime'], filt=v['filters'], ra=v['s_ra'], dec=v['s_dec']) for v in z.json().get('data', []) if v['t_min']], (z if isinstance(z, str) else z.status_code)
def lco(a):
    x = box(*a); iso = lambda v: Time(max(v, 2456658.5), format='jd').isot[:19]
    if x[5] < 2456700: return [], 200
    L = []; st = 200
    for k in range(a[0], a[1] + 1, 6):
        z = q('https://archive-api.lco.global/frames/', dict(covers=f'POINT({r[k]:.4f} {d[k]:.4f})', start=iso(G[k] - 16), end=iso(G[k] + 16), limit=200, configuration_type='EXPOSE')); 
        if isinstance(z, str) or z.status_code != 200: st = z if isinstance(z, str) else z.status_code; continue
        L += [dict(name=v['basename'], inst=str(v.get('telescope_id')) + ' ' + str(v['instrument_id']), jd=Time(v['observation_date'].rstrip('Z')).jd + float(v['exposure_time'] or 0) / 172800, exp=v['exposure_time'], filt=v['primary_optical_element'], ra=float(r[k]), dec=float(d[k]), red=v['reduction_level'], public=v['public_date']) for v in z.json()['results']]
    return L, st
def gem(a):
    x = box(*a); f = lambda v: Time(v, format='jd').strftime('%Y%m%d'); z = q(f"https://archive.gemini.edu/jsonsummary/canonical/imaging/science/{f(x[4])}-{f(x[5])}/ra={x[0]-.3:.3f}-{x[1]+.3:.3f}/dec={x[2]-.3:.3f}-{x[3]+.3:.3f}/notengineering"); 
    if isinstance(z, str) or z.status_code != 200: return [], (z if isinstance(z, str) else z.status_code)
    return [dict(name=v['name'], inst=v['instrument'], jd=Time(v['ut_datetime'].replace(' ', 'T')).jd, exp=v['exposure_time'], filt=v['filter_name'], ra=v['ra'], dec=v['dec']) for v in z.json() if v.get('ra') is not None], 200
def koa(a):
    x = box(*a); iso = lambda v: Time(v, format='jd').iso[:10]; L = []; st = 200
    for t, c in (('koa_lris', 'filter'), ('koa_deimos', 'filter'), ('koa_esi', 'filter')):
        z = q('https://koa.ipac.caltech.edu/TAP/sync', dict(query=f"select koaid,instrume,ut,date_obs,elaptime,{c},ra,dec from {t} where ra between {x[0]-.3:.3f} and {x[1]+.3:.3f} and dec between {x[2]-.3:.3f} and {x[3]+.3:.3f} and koaimtyp='object' and date_obs between '{iso(x[4])}' and '{iso(x[5])}'", format='csv')); 
        if isinstance(z, str) or z.status_code != 200 or not z.text.lower().startswith('koaid'): st = (z if isinstance(z, str) else str(z.status_code) + ' ' + z.text[:80].replace('\n', ' ')); continue
        for l in z.text.strip().split('\n')[1:]:
            v = l.split(','); 
            try: L.append(dict(name=v[0], inst=v[1], jd=Time(v[3] + 'T' + v[2]).jd, exp=v[4], filt=v[5], ra=float(v[6]), dec=float(v[7])))
            except Exception: pass
    return L, st
R = dict(eso=(eso, .8), mast=(mast, .15), lco=(lco, 9), gemini=(gem, .12), koa=(koa, .2))
def go(k):
    f, rad = R[k]; L = {}; st = collections.Counter()
    with ThreadPoolExecutor(2) as ex:
        for a, b in ex.map(f, P): st[str(b)] += 1; L.update({v['name']: v for v in a})
    L = list(L.values())
    if L:
        a, b = at(np.array([v['jd'] for v in L]))
        for v, x, y in zip(L, a, b): v.update(pra=float(x), pdec=float(y), sep=float(np.hypot((v['ra'] - x) * np.cos(np.radians(y)), v['dec'] - y)))
    K = [v for v in L if v['sep'] < rad]; return k, dict(status=dict(st), pieces=len(P), listed=len(L), near=sorted(K, key=lambda v: v['jd']))
with ThreadPoolExecutor(5) as ex:
    for w in as_completed([ex.submit(go, k) for k in R]): k, v = w.result(); res[k] = v; json.dump(res, open(out, 'w'), indent=0); print(k, v['status'], 'listed', v['listed'], 'near', len(v['near']), collections.Counter((x['inst'], time.strftime('%Y-%m-%d', time.gmtime((x['jd'] - 2440587.5) * 86400))) for x in v['near']).most_common(14), flush=True)
json.dump(res, open(out, 'w'), indent=0)
