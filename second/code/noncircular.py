"""Added after the lock, not in RULES.md: where would an orbit from the REPORTED single positions alone (no TESS, no sums) put each new image, and how large is that error ellipse? noncircular.py A11|A14"""
import sys, json; from link import *
z = solve(old); T, U = predict(z['x'], z['cov'], EP, JD, O); d = diff(RA, DE, T[:, 0], T[:, 1]); o = []
for i in np.where(~old)[0]:
    w, V = np.linalg.eigh(U[i] + np.diag(SG[i]**2)); a = dict(object=OB, image=P[i]['image'], night=str(NI[i]), label=P[i]['kind'], measured_minus_predicted=d[i].round(2).tolist(), ellipse_1sigma=np.sqrt(w[::-1]).round(3).tolist(), in_sigma_along_across=[round(float(d[i] @ V[:, 1] / w[1]**.5), 2), round(float(d[i] @ V[:, 0] / w[0]**.5), 2)]); a['strip_3sigma_area_arcsec2'] = round(float(np.pi * 9 * np.sqrt(w[0] * w[1])), 1); o.append(a); print(a['night'], a['label'], 'miss', a['measured_minus_predicted'], 'ellipse', a['ellipse_1sigma'], 'along/across sigma', a['in_sigma_along_across'], 'area', a['strip_3sigma_area_arcsec2'])
json.dump(o, open(f'second/noncircular_{OB}.json', 'w'), indent=1)
