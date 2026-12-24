"""Reviewer: barycentric osculating elements at JD 2460000.5 TDB from my own fits (to compare with session G's numbers carried to the frame of Han et al. 2026)."""
import sys, json, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); import rev_nb as N
T0 = 2458668.5; T1 = 2460000.5; mu = sum(N.GM.values())
for f, o in ((sys.argv[1], 'p1'), (sys.argv[2], 'p2')):
    y = np.array(json.load(open(f))[o]['state']); s = N.prop(y, T0, [T1])(T1); R = np.array([[1, 0, 0], [0, np.cos(N.EPS), np.sin(N.EPS)], [0, -np.sin(N.EPS), np.cos(N.EPS)]]); r = R @ s[:3]; v = R @ s[3:]
    h = np.cross(r, v); rn = np.linalg.norm(r); e = np.linalg.norm(np.cross(v, h) / mu - r / rn); a = 1 / (2 / rn - v @ v / mu)
    print(o, 'barycentric at JD %.1f: a %.3f e %.4f i %.3f q %.2f, distance from the barycentre %.2f au' % (T1, a, e, np.degrees(np.arccos(h[2] / np.linalg.norm(h))), a * (1 - e), rn))
