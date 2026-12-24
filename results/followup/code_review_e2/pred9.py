import json, numpy as np, orb, fit9
f = fit9.fit(fit9.G); N = [('c4d_190126_080828 z', 58509.3399), ('c4d_190223_050929 z', 58537.2152), ('c4d_190223_054347 z', 58537.2390), ('c4d_190606_230807 g', 58640.9645), ('c4d_180312_060456 r', 58189.2540), ('c4d_180312_062843 r', 58189.2705), ('c4d_180312_060258 g', 58189.2526), ('c4d_180312_062645 g', 58189.2691)]
out = {}
for n, m in N:
    p, jd = orb.site_ctio(m); q = f.predict(jd, p, n=600)[0]; out[n] = q; print(n, 'RA %.5f Dec %.5f 1 sigma %.2f x %.2f arcsec PA %.0f r %.2f' % (q['ra'], q['dec'], q['major'], q['minor'], q['pa'], q['r']), flush=True)
json.dump(out, open('/root/work/rev2/pred9.json', 'w'))
