"""C35: the ZTF orbit (open/pred/C35_orbit.json, 142 images) turned into eight places whose errors give back its element errors; then the TESS sectors that hold it."""
from second import *
j = json.load(open(R / 'pred/C35_orbit.json')); b = np.array(j['best_bary']); jd = j['best_jd']; md = 58776.69; ob = []; O = orbit.Orbits(np.repeat(b[None], 2, 0), np.full(2, jd), cloud.tdb(md - 70), cloud.tdb(md + 70)); E = float(sys.argv[1])
for t in np.linspace(md - 63, md + 60, 8): ra, de = known.unit2sky(O.seen(cloud.tdb(t), cloud.site_xyz('ztf', t))[0]); ob.append([float(t), float(ra[0]), float(de[0]), E, 'ztf'])
json.dump(ob, open(os.environ['S'] + '/work/C35_obs.json', 'w')); C = cloud.Cloud('C35', n=4000, span=80); f = orbfit.fit(C, [tuple(o) for o in ob]); P = draws(f, 4000, 1, 1.); el = orbit.elements(*C.m.state(P)); print('chi', round(f['chi'], 2), f['prob'], f['el'], f['res'][:3])
for k in ('a', 'e', 'i', 'node', 'peri', 'q'): print(k, np.percentile(el[k], [2.5, 50, 97.5]).round(4), 'ZTF', j['elements'][k][::2])
S = orbit.pack(C.fr, P[:1500], np.zeros(1500)); S['Rsun'] = float(np.linalg.norm(C.m.R0)); rows = orbit.predict(S, V=C.o['V'], min_frac=.05, log=None); json.dump(dict(no='C35', rows=rows), open(SC / 'plan_C35.json', 'w'))
for r in rows: print(r['sector'], r['cam'], r['ccd'], 'on', r['frac'], r['x'], r['y'], 'rate', r['rate'][1], 'V', r['V'][1], r['len_px'], r['wid_px'], 'mid', known.mids()[r['sector']])
