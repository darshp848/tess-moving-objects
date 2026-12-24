"""Which SDSS fields hold the place at the time of the scan. python sdssfields.py ORBIT.json FIELDS.csv [margin arcmin]"""
import sys, json, numpy as np, eph
o = json.load(open(sys.argv[1])); A = np.genfromtxt(sys.argv[2], delimiter=',', skip_header=2); jd = A[:, 9] + 2400000.5; k = (jd > 2.451e6) & (jd < 2.4553e6); A, jd = A[k], jd[k]; print(len(A), 'fields', jd.min(), jd.max())
F = eph.integrate(np.array(o['state']), o['epoch'], jd.min() - 5, jd.max() + 5); u, iv = np.unique(np.round(jd, 3), return_inverse=True); r, d = (np.ravel(x) for x in eph.sky(F, u, '645')); r, d = r[iv], d[iv]; c = np.cos(np.radians(d)); s = np.hypot((A[:, 3] - r) * c, A[:, 4] - d) * 60; i = np.argsort(s)[:14]
for j in i: print(f'run {A[j, 0]:.0f} camcol {A[j, 1]:.0f} field {A[j, 2]:.0f} JD {jd[j]:.5f} place {r[j]:.4f} {d[j]:.4f} centre {s[j]:.1f} arcmin away, dE {(r[j] - A[j, 3]) * c[j] * 60:+.1f} dN {(d[j] - A[j, 4]) * 60:+.1f}')
