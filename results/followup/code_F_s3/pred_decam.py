import sys, json, numpy as np
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O
F = json.load(open(O.W / 'fits0.json')); D = json.load(open(O.W / 'ls_list.json')); R = {}
for q in D['rows'].values(): R.setdefault(q['file'][:17], q)
R = sorted(R.values(), key=lambda q: q['mjd']); out = {}
for k in sys.argv[1:] or ('tess2+2018+sep17', 'tess2+2018'):
    s, cov = np.array(F[k]['s']), np.array(F[k]['cov']); print('fit', k)
    P = O.predict(s, cov, np.array([q['mjd'] + q['exptime'] / 172800 for q in R]), 'decam', n=3000)
    for q, (ra, de, cv, r) in zip(R, P):
        print('  %s %s %3.0fs mid MJD %.5f  RA %.6f Dec %.6f  cov E,N arcsec^2 [%.3f %.3f %.3f]  sd %.2f %.2f' % (q['file'][:17], q['filt'], q['exptime'], q['mjd'] + q['exptime'] / 172800, ra, de, cv[0, 0], cv[0, 1], cv[1, 1], np.sqrt(cv[0, 0]), np.sqrt(cv[1, 1])))
        out.setdefault(k, {})[q['file'][:17]] = dict(ra=ra, dec=de, cov=cv.tolist(), filt=q['filt'], mjd_mid=q['mjd'] + q['exptime'] / 172800)
json.dump(out, open(O.W / 'pred_decam.json', 'w'), indent=1)
