"""Known distant objects of G 21.8 to 22.7 as a test of css.py. Places from JPL Horizons for G96. python css_known.py pick | run"""
import sys, json, time, requests, numpy as np; from astropy.time import Time
S = '/tmp/claude-0/s/710951617327/scratchpad/'
def get_(u, **k):
    for i in range(6):
        try:
            z = requests.get(u, **k)
            if z.ok: return z
        except requests.RequestException: pass
        time.sleep(2 + 2 * i)
    raise IOError('no answer')
def hor(name, jds):
    out = []
    for i in range(0, len(jds), 40):
        t = get_('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND=f"'{name}'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'G96'", TLIST=' '.join(f"'{j:.6f}'" for j in jds[i:i + 40]), QUANTITIES="'1,9,36'", ANG_FORMAT='DEG', CSV_FORMAT='YES', TIME_DIGITS='FRACSEC', EXTRA_PREC='YES'), timeout=60).text
        for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines(): v = [x.strip() for x in l.split(',')]; out.append((float(v[3]), float(v[4]), float(v[5]), v[7], v[8]))
    return out
if sys.argv[1] == 'pick':
    q = requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params={'fields': 'pdes,name,H,a,e,i,om,w,ma,epoch,condition_code,data_arc', 'sb-class': 'TNO', 'sb-cdata': json.dumps({'AND': ['H|LT|8.2', 'condition_code|LE|3', 'q|RG|28|45']})}, timeout=90).json(); D = q['data']; print(len(D)); ob = np.radians(23.4392911); L = []; import eph
    for D1 in D:
        H, a, e, i, om, w, ma, ep = [float(x) for x in D1[2:10]]; j = Time('2023-11-20').jd; M = np.radians(ma) + .01720209895 / a ** 1.5 * (j - ep); E = M
        for _ in range(30): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E); i, om, w = np.radians([i, om, w]); cw, sw, co, so, ci, si = np.cos(w), np.sin(w), np.cos(om), np.sin(om), np.cos(i), np.sin(i); X = np.array([(co * cw - so * sw * ci) * x + (-co * sw - so * cw * ci) * y, (so * cw + co * sw * ci) * x + (-so * sw + co * cw * ci) * y, sw * si * x + cw * si * y]); X = np.array([X[0], X[1] * np.cos(ob) - X[2] * np.sin(ob), X[1] * np.sin(ob) + X[2] * np.cos(ob)]); r = np.linalg.norm(X); V = H + 5 * np.log10(r * (r - .9)); ra, de = np.degrees(np.arctan2(X[1], X[0])) % 360, np.degrees(np.arcsin(X[2] / r)); c = np.radians([ra, de]); b = np.degrees(np.arcsin(np.sin(c[1]) * np.sin(np.radians(27.13)) + np.cos(c[1]) * np.cos(np.radians(27.13)) * np.cos(c[0] - np.radians(192.86))))
        if 21.9 < V < 22.8 and 5 < de < 42 and abs(b) > 8: L.append((D1[0], D1[1], round(V, 2), round(ra, 1), round(de, 1), round(b), round(r, 1)))
    L.sort(key=lambda v: v[2]); print(len(L)); [print(v) for v in L]

if sys.argv[1] == 'run':
    import css, os, eph; from concurrent.futures import ThreadPoolExecutor
    def inside(fov, r, d):
        P = np.array([[float(x) for x in v.split(':')] for v in fov.split(',')]); x = ((P[:, 0] - r + 180) % 360 - 180) * np.cos(np.radians(d)) * 3600; y = (P[:, 1] - d) * 3600; c = x * np.roll(y, -1) - np.roll(x, -1) * y; L = np.hypot(np.roll(x, -1) - x, np.roll(y, -1) - y); q = c / L; return float(q.min() if q.sum() > 0 else (-q).min())
    nm, a, b, nmax = sys.argv[2], Time(sys.argv[3]).jd, Time(sys.argv[4]).jd, int(sys.argv[5]); T = np.arange(a, b, 1.); E = np.array([[v[0], v[1]] for v in hor(nm, T)]); I = {}
    for k in range(0, len(T) - 7, 8):
        q = E[k:k + 9]; c = q.mean(0); w = np.hypot((q[:, 0] - c[0]) * np.cos(np.radians(c[1])), q[:, 1] - c[1]).max() * 60 + 1.5
        try: D = get_('https://catch-api.astro.umd.edu/fixed', params=dict(ra=f'{c[0]:.5f}', dec=f'{c[1]:.5f}', sources='catalina_lemmon', start_date=Time(T[k], format='jd').iso[:16], stop_date=Time(T[k] + 8, format='jd').iso[:16], radius=round(float(w), 1)), timeout=90).json()['data']
        except Exception as e: print('list failed', e); continue
        for v in D: I[v['product_id']] = v
    L = [dict(jd_mid=css.fix((v['mjd_start'] + v['mjd_stop']) / 2 + 2400000.5, v['product_id']), wrong=abs(css.fix((v['mjd_start'] + v['mjd_stop']) / 2 + 2400000.5, v['product_id']) - (v['mjd_start'] + v['mjd_stop']) / 2 - 2400000.5) > .5, cutout=v['cutout_url'].split('?')[0], product=v['product_id'], fov=v['fov']) for v in I.values()]; L.sort(key=lambda v: v['jd_mid']); P = hor(nm, [v['jd_mid'] for v in L]); L = [(v, p) for v, p in zip(L, P) if inside(v['fov'], p[0], p[1]) > 20]; N = {}
    for v, p in L: N.setdefault((int(v['jd_mid'] - .2), v['product'].split('_')[-3]), []).append((v, p))
    print(nm, 'images', len(L), 'nights/fields', len(N), 'V', P[0][2] if P else None, flush=True); out = []; wh = lambda J: (np.interp(J, T, E[:, 0], left=0, right=0), np.interp(J, T, E[:, 1], left=0, right=0))
    for (k, fd), X in list(sorted(N.items()))[:nmax]:
        if len(X) < 3 or (os.environ.get('DEC') and not X[0][0]['wrong']): continue     # DEC=1: only nights with a corrected date
        t = time.time(); r = css.night([v for v, _ in X], [(p[0], p[1]) for _, p in X], wh); r['pos_err'] = r.get('pos_err'); r.update(object=nm, V=X[0][1][2], field=fd); out.append(r); print(Time(k + .7, format='jd').iso[:10], fd, 'V', X[0][1][2], {q: r.get(q) for q in ('state', 'n', 'nref', 'sn', 'sn_exact', 'dE', 'dN', 'G', 'static_sn', 'star_near', 'noise_scale', 'zero', 'fwhm', 'm5_images', 'per_image', 'best_width', 'controls', 'controls_ge5', 'control_max', 'pos_err', 'err_exact', 'flux_exact')}, round(time.time() - t), 's', flush=True)
    json.dump(out, open(f'../../results/archive/css_known_{"dates_" if os.environ.get("DEC") else ""}{nm.replace(" ", "")}.json', 'w'), indent=0)
