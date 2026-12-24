"""All Mt Lemmon / Bok / Spacewatch nights of one of our objects, one shard. python css_obj.py NAME k n   (needs the pushed rule in RULES.txt)
python css_obj.py NAME places  : writes the predicted places only, no pixel"""
import sys, json, os, time, numpy as np, eph, places; from astropy.time import Time
R = '../../results/archive/'; CF = dict(s17=('s17_orbit8.json', 21.94, 23.15 * 22.20, 1.0), p4=('peak4_orbit3.json', 22.35, 35.34 * 34.5, 1.25), peak3=('peak3_orbit.json', 22.4, 42.18 * 41.5, 1.0), a14=('a14_orbit.json', 21.94, 14.93 * 14.05, 1.0), a11=('a11_orbit.json', 22.20, 35.44 * 34.6, 1.5), a21=('a21_orbit.json', 21.95, 41.0 * 40.1, 1.5), a13=('a13_orbit.json', 22.45, 37.57 * 36.65, 1.0), a5=('a5_orbit.json', 22.13, 45.55 * 44.6, 1.5), a4=('a4_orbit.json', 22.45, 38.80 * 37.85, 1.0)); nm = sys.argv[1]; f, g0, rd, rad = CF[nm]; SITE = dict(catalina_lemmon='G96', catalina_bokneosurvey='V00', spacewatch='691')
o = json.load(open(R + f)); F = eph.integrate(np.array(o['state']), o['epoch'], 2452600, 2461420); L = [v for v in json.load(open(R + f'{nm}_catch.json'))['images'] if v['edge_arcsec'] > 12]; N = {}
for v in L: fd = '' if v['source'] == 'spacewatch' else v['product'].split('_')[-3 if v['source'] == 'catalina_lemmon' else -3]; N.setdefault((int(v['jd_mid'] - .2), v['source'], fd), []).append(v)
FROM, TO, STEP = (os.environ.get(q, z) for q, z in (('FROM', '2000'), ('TO', '2100'), ('STEP', ''))); K = sorted(k for k in N if len(N[k]) >= 2 and FROM <= Time(k[0] + .7, format='jd').iso[:10] < TO)     # stepwise reading: only the nights of one step
def G(j): a, d, D, r = eph.sky(F, np.atleast_1d(j), '568', True); return float(g0 + 5 * np.log10(np.ravel(D)[0] * np.ravel(r)[0] / rd))
if sys.argv[2] == 'places':
    if o.get('cov'): P = places.places(o, [(float(np.mean([v['jd_mid'] for v in N[k]])), SITE[k[1]]) for k in K], n=300)
    else:     # A11: the file of the orbit has no covariance, so no error axes
        P = []
        for k in K: j = float(np.mean([v['jd_mid'] for v in N[k]])); a, d = [np.ravel(x) for x in eph.sky(F, np.array([j - 1 / 48, j, j + 1 / 48]), SITE[k[1]])[:2]]; P.append(dict(jd=j, ra=a[1], dec=d[1], axes=(float('nan'),) * 2, rateE=(a[2] - a[0]) * np.cos(np.radians(d[1])) * 3600, rateN=(d[2] - d[0]) * 3600))
    with open(R + f'{nm}_css_places{STEP}.csv', 'w') as g:
        g.write('night,source,field,images,exposure_s,middle_utc,ra_deg,dec_deg,error_axis1_arcsec,error_axis2_arcsec,motion_E_arcsec_h,motion_N_arcsec_h,G_expected,search_radius_arcsec\n')
        for k, p in zip(K, P): X = N[k]; g.write(f"{Time(k[0] + .7, format='jd').iso[:10]},{k[1]},{k[2]},{len(X)},{X[0]['exp']:.0f},{Time(p['jd'], format='jd').iso[:19]},{p['ra']:.5f},{p['dec']:.5f},{p['axes'][0]:.2f},{p['axes'][1]:.2f},{p['rateE']:.2f},{p['rateN']:.2f},{G(p['jd']):.2f},{rad}\n")
    print(nm, 'nights', len(K), 'images', sum(len(N[k]) for k in K)); sys.exit()
import css; k0, n0 = int(sys.argv[2]), int(sys.argv[3]); out = R + f'css_{nm}_{k0}of{n0}.json'; D = json.load(open(out)) if os.path.exists(out) else []; import glob; done = {tuple(d['key']) for g_ in glob.glob(R + f'css_{nm}_*of*.json') for d in json.load(open(g_)) if d['state'] == 'ok'}; D = [d for d in D if d['state'] == 'ok']; W = '/tmp/claude-0/s/710951617327/scratchpad/css/'
def wh(J): a, d = eph.sky(F, np.asarray(J), '568')[:2]; return np.ravel(a), np.ravel(d)
LB = {tuple(d['key']): d['state'] for g_ in glob.glob(R + f'cssok_{nm}_*.json') for d in json.load(open(g_))}; K = [k for k in K if LB.get(k) != 'wrong'] + [k for k in K if LB.get(k) == 'wrong']     # nights with a wrong time label last
for i, k in enumerate(K):
    if k in done: continue
    try: os.close(os.open(W + f'claim_{nm}_{k[0]}_{k[1]}_{k[2]}', os.O_CREAT | os.O_EXCL))     # another process has this night
    except FileExistsError: continue
    X = N[k]; t = time.time()
    try: r = css.night(X, [(v['ra'], v['dec']) for v in X], wh, src=k[1], rad=rad, refs=k[1] == 'catalina_lemmon', save=W + f'ctl_{nm}_{k[0]}_{k[1]}_{k[2]}.npz')
    except Exception as e: r = dict(state='program error ' + repr(e)[:150])
    r.update(place_orbit=o.get('name', '') + ' ' + o.get('step', 'start'), key=list(k), night=Time(k[0] + .7, format='jd').iso[:10], G_exp=round(G(k[0] + .7), 2), exp=X[0]['exp'], n_listed=len(X))
    if r['state'] == 'ok': fl = 10 ** (-.4 * (r['G_exp'] - 22)); r['sn_expected'] = round(fl / r['err_exact'], 2)
    D.append(r); json.dump(D, open(out, 'w'), indent=0, default=float); print(time.strftime('%H:%M:%S', time.gmtime()), r['night'], k[1][:14], k[2], r['state'], {q: r.get(q) for q in ('n', 'sn', 'sn_expected', 'sn_exact', 'dE', 'dN', 'G', 'G_exp', 'static_sn', 'star_near', 'fwhm', 'per_image', 'best_width', 'controls', 'controls_ge5')}, round(time.time() - t), 's', flush=True)
