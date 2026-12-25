"""C28: one orbit through the S35 track, the DECam place and the S8 2-4 track. Speeds over escape allowed; no prior on the radial speed worth naming."""
from second import *
src = open(orbfit.__file__).read(); src = src.replace('40 * np.maximum(u - .95, 0)', '40 * np.maximum(u - 1.5, 0)'); ns = dict(__name__='ofree'); exec(compile(src, 'ofree', 'exec'), ns); ns['cloud'] = cloud
j = json.load(open(SC / 'p3_C28_8_2_4.json')) if (SC / 'p3_C28_8_2_4.json').exists() else None; t = j['test']; ch = tuple(j['chip']); O = known.tess(8); C = cloud.Cloud('C28', n=4000, span=80); ex = []
for q, (ra, de) in zip(t['btjd'], t['radec']): ts = q - O(q) @ known.sky2unit(ra, de) / C_; ex.append((ts + 2457000 - 2400000.5 - 69.184 / 86400, ra, de, 4., np.asarray(O(ts))))
ob = places('C28'); f0 = orbfit.fit(C, ob + ex); out = {}
for nm, o, tess in (('all', ob + ex, 15.), ('without DECam', ex, 15.), ('S35 track with errors twice as large', ob + ex, 30.)):
    f = ns['fit'](C, o, p0=f0['p'], tess=tess, prior=.05); P = np.random.default_rng(1).multivariate_normal(f['p'], f['C'], 2000, check_valid='ignore'); X, V = C.m.state(P); el = orbit.elements(X, V); pc = {k: np.percentile(el[k], [2.5, 50, 97.5]).round(3).tolist() for k in ('e', 'q', 'i', 'node', 'peri', 'r')}; S = orbit.pack(C.fr, f['p'][None], np.zeros(1))
    out[nm] = dict(chance=round(f['prob'], 3), chi=round(f['chi'], 2), dof=f['dof'], energy=round(f['bound'], 4), el=f['el'], range95=pc, share_e_over_1=round(float((el['e'] > 1).mean()), 2), res=f['res'], jd_tdb=float(S['jd'][0]), bary_icrf_au_aud=S['bary'][0].tolist(), helio=S['helio'][0].tolist()); print(nm, json.dumps(out[nm]), flush=True)
    if nm == 'all': F = f
    if nm == 'without DECam': G = f
L = [l for l in open(os.environ['S'] + '/work/C28_years.txt') if l[:2] == '58' or l[:2] == '59' or l[:2] == '60']; r = ns['where'](F, [float(l.split()[0]) for l in L], ['decam'] * len(L)); pl = []
for l, q in zip(L, r): pl.append(dict(mjd=float(l.split()[0]), band=l.split()[1], image=next(x for x in l.split() if x.startswith('c4d')), ra=round(q[0], 6), dec=round(q[1], 6), sigma_arcsec=[round(q[2], 2), round(q[3], 2)])); print(pl[-1])
q = ns['where'](G, [ob[0][0]], ['decam'])[0]; out['decam_place_predicted_from_tess_alone'] = dict(ra=q[0], dec=q[1], sigma=[q[2], q[3]], measured_minus_predicted_arcsec=[round((ob[0][1] - q[0]) * np.cos(np.radians(q[1])) * 3600, 2), round((ob[0][2] - q[1]) * 3600, 2)]); print(out['decam_place_predicted_from_tess_alone'])
out['places'] = pl; json.dump(out, open(SC / 'joint28.json', 'w'), default=float)
