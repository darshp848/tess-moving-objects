"""Predict the two SDSS places of 2009 from my own fit of the five DECam positions of 2018 to 2024 only, then fit all seven."""
import sys
src = open('own_nbody.py', encoding='utf-8').read().replace("JD2456400.5", "JD2455000.5").replace("'1760'", "'2320'")
src = src[:src.index("start = moved(")]
a, b = src.index("E = horizons('0', 'W84@399'"), src.index("lo, hi = ")
src = src[:a] + """E = np.zeros((len(allt), 3)); SITE = [o['site'] for o in O] + ['W84'] * 4
for s0 in set(SITE):
    I = [i for i, q in enumerate(SITE) if q == s0]; tb = horizons('0', s0 + '@399', TLIST="'" + ','.join(f'{allt[i]:.7f}' for i in I) + "'")
    for i in I: E[i] = -tb[np.argmin(abs(tb[:, 0] - allt[i])), 1:4]
""" + src[b:].replace("lo, hi = EP - 2 * 25", "lo, hi = EP - 2 * 670")
exec(src)
D5 = [i for i, o in enumerate(O) if o['site'] == 'W84']; S2 = [i for i, o in enumerate(O) if o['site'] == '645']
start = moved('s17_orbit4.json'); st, C, r, chi = fit(D5, start + sc * np.array([3, -2, 2, 5, -5, 5])); print(f'DECam only: {len(D5)} positions, chi2 {chi:.1f} for {2 * len(D5) - 6}; {time.time() - T0:.0f} s')
for k in S2: p, er = pred(st, C, k); d = diff((ra[k], de[k]), p); print(f"  {O[k]['image']}: SDSS minus prediction {d[0]:+.2f} {d[1]:+.2f} arcsec; prediction error {er[0]:.2f} {er[1]:.2f}")
s7, C7, r7, c7 = fit(range(n), st); print(f'all {n}: chi2 {c7:.1f} for {2 * n - 6} free; largest residual {np.max(np.hypot(*r7.T)):.2f} arcsec')
X, V = s7[:3], s7[3:]; mu = K2 * 1.0013418; R = np.linalg.norm(X); a = 1 / (2 / R - V @ V / mu); h = np.cross(X, V); e = np.linalg.norm(np.cross(V, h) / mu - X / R); print(f'barycentric a {a:.3f} e {e:.4f} q {a * (1 - e):.2f} r {R:.2f} au; {time.time() - T0:.0f} s')
