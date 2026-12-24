"""SDSS catalogue detections (PhotoObjAll, every scan) near the predicted place: python sdsscat.py ORBIT.json 'jd run camcol field0 field1' ..."""
import sys, json, io, csv, numpy as np, ls1, places
o = json.load(open(sys.argv[1]))
for z in sys.argv[2:]:
    jd, run, cc, f0, f1 = z.split(); p = places.places(o, [(float(jd), '645')])[0]; e = 60 / 3600
    q = f"select p.objID,p.field,p.mode,p.type,p.ra,p.dec,p.psfMag_u u,p.psfMag_g g,p.psfMag_r r,p.psfMag_i i,p.psfMag_z z,p.psfMagErr_g eg,p.psfMagErr_r er,p.psfMagErr_i ei,p.psfMagErr_z ez,p.rowv,p.colv,p.rowvErr,p.colvErr,p.mjd,p.TAI_r tai from PhotoObjAll p where p.run={run} and p.camcol={cc} and p.field between {f0} and {f1} and p.ra between {p['ra'] - e / np.cos(np.radians(p['dec']))} and {p['ra'] + e / np.cos(np.radians(p['dec']))} and p.dec between {p['dec'] - e} and {p['dec'] + e}"
    q = q.replace('p.mjd,p.TAI_r tai', 'p.mjd,p.rowc_r rowc,p.colc_r colc')
    t = ls1.get('https://skyserver.sdss.org/dr16/SkyServerWS/SearchTools/SqlSearch', dict(cmd=q, format='csv')).text; L = list(csv.DictReader(io.StringIO('\n'.join(t.splitlines()[1:])))); print('run', run, 'place', round(p['ra'], 5), round(p['dec'], 5), 'objects', len(L)); iv = np.linalg.inv(np.array(p['cov']) + np.eye(2) * .3 ** 2); c = np.cos(np.radians(p['dec'])); R = []
    if not L: print(t[:300])
    for x in L: d = np.array([(float(x['ra']) - p['ra']) * c, float(x['dec']) - p['dec']]) * 3600; R.append((float(d @ iv @ d), d, x))
    for k, d, x in sorted(R, key=lambda v: v[0])[:6]: print(f"   chi2 {k:8.1f} E {d[0]:+.2f} N {d[1]:+.2f} mode {x['mode']} type {x['type']} g {float(x['g']):.2f}+-{float(x['eg']):.2f} r {float(x['r']):.2f}+-{float(x['er']):.2f} i {float(x['i']):.2f}+-{float(x['ei']):.2f} z {float(x['z']):.2f}+-{float(x['ez']):.2f} v {float(x['rowv']):.3f}+-{float(x['rowvErr']):.3f} {float(x['colv']):.3f}+-{float(x['colvErr']):.3f} field {x['field']} row {x.get('rowc')} col {x.get('colc')} id {x['objID']} ra {x['ra']} dec {x['dec']}")
    json.dump(L, open(f"{ls1.SP}/sdss_{run}.json", 'w'))
