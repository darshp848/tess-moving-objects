"""Orbit of the Sector 17 object without both sightings on chip S30 (2018-10-15 and 2023-10-25): does it still predict them, and the others left out in turn?"""
src = open('own_nbody.py', encoding='utf-8').read().replace("JD2456400.5", "JD2455000.5").replace("'1760'", "'2320'"); src = src[:src.index("start = moved(")]
a, b = src.index("ztf = np.array"), src.index("lo, hi = ")
src = src[:a] + """allt = np.array(jd); SITE = [o['site'] for o in O]; E = np.zeros((len(allt), 3))
for s0 in sorted(set(SITE)):
    W = [i for i, q in enumerate(SITE) if q == s0]; tl = sorted({round(float(allt[i]), 6) for i in W}); tb = horizons('0', s0 + '@399', TLIST="'" + ','.join(f'{t:.6f}' for t in tl) + "'")
    for i in W: E[i] = -tb[np.argmin(abs(tb[:, 0] - allt[i])), 1:4]
""" + src[b:].replace("lo, hi = EP - 2 * 25", "lo, hi = EP - 2 * 670")
exec(src)
st0 = moved('s17_orbit4.json'); S30 = [i for i, o in enumerate(O) if o['image'][4:10] in ('181015', '231025')]; print('left out:', [O[i]['image'] for i in S30])
for name, out in (('nothing', []), ('both S30 sightings', S30), ('both S30 and the one beside the bad column', S30 + [i for i, o in enumerate(O) if '180902' in o['image']])):
    u = [i for i in range(n) if i not in out]
    if 2 * len(u) < 7: print(name, 'too few left'); continue
    s1, C1, r1, c1 = fit(u, st0); print(f'without {name}: {len(u)} positions, chi2 {c1:.1f} for {2 * len(u) - 6}')
    for k in out: p, er = pred(s1, C1, k); d = diff((ra[k], de[k]), p); print(f"   {O[k]['image']}: found {d[0]:+.2f} {d[1]:+.2f} arcsec from the predicted place, prediction error {er[0]:.2f} {er[1]:.2f}")
print('seconds', round(time.time() - T0))
