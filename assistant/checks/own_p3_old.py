"""Signal 3: does an orbit from the 11 DECam positions alone (2017 to 2024) land on the six older nights (SDSS 2004, Pan-STARRS 2010 to 2014)? Own n-body code."""
import json, subprocess
src = open('own_nbody.py', encoding='utf-8').read().replace("JD2456400.5", "JD2453300.5").replace("'1760'", "'3000'"); src = src[:src.index("start = moved(")]
D = json.load(open('peak3_final.json')); o0 = D['orbit']; json.dump({'state': o0['barycentric_icrf_state_au_auday'], 'epoch': o0['epoch_jd_tdb']}, open('p3_state.json', 'w'))
OLD = json.loads(subprocess.run(['git', '-C', 'tess-moving-objects', 'show', 'origin/archive-hunt:results/archive/peak3/results.json'], capture_output=True, text=True, encoding='utf-8').stdout)['passing']
NEW = [dict(image=o['image'], jd_mid=o['mjd_mid_utc'] + 2400000.5, ra=o['ra_deg'], dec=o['dec_deg'], sig=[o['sigma_ra_cosdec_arcsec'], o['sigma_dec_arcsec']], site='W84') for o in D['observations']]
NEW += [dict(image='night ' + o['night'], jd_mid=o['jd_utc_mid'], ra=o['ra_deg'], dec=o['dec_deg'], sig=[o['sigma_ra_cosdec_arcsec'], o['sigma_dec_arcsec']], site=o['station']) for o in OLD]
json.dump(NEW, open('p3_positions.json', 'w'))
a, b = src.index("extra = {"), src.index("lo, hi = ")
src = src[:a] + """allt = np.array(jd); SITE = [o['site'] for o in O]; E = np.zeros((len(allt), 3))
for s0 in sorted(set(SITE)):
    W = [i for i, q in enumerate(SITE) if q == s0]; tl = sorted({round(float(allt[i]), 6) for i in W}); tb = horizons('0', s0 + '@399', TLIST="'" + ','.join(f'{t:.6f}' for t in tl) + "'")
    for i in W: E[i] = -tb[np.argmin(abs(tb[:, 0] - allt[i])), 1:4]
""" + src[b:].replace("lo, hi = EP - 2 * 25", "lo, hi = EP - 2 * 1015"); src = src.replace("s17_positions.json", "p3_positions.json")
exec(src)
st0 = moved('p3_state.json'); dec = [i for i in range(n) if O[i]['site'] == 'W84']; old = [i for i in range(n) if i not in dec]
s1, C1, r1, c1 = fit(dec, st0); print(f'DECam only: {len(dec)} positions, chi2 {c1:.1f} for {2 * len(dec) - 6}')
for k in old: p, er = pred(s1, C1, k); d = diff((ra[k], de[k]), p); print(f"   {O[k]['image']} ({O[k]['site']}): found {d[0]:+.2f} {d[1]:+.2f} arcsec from my prediction; prediction error {er[0]:.2f} {er[1]:.2f}, measuring error {sg[k][0]:.2f} {sg[k][1]:.2f}")
s2, C2, r2, c2 = fit(range(n), s1); print(f'all {n}: chi2 {c2:.1f} for {2 * n - 6}; rise {c2 - c1:.1f} for {2 * len(old)} more numbers; rms {np.sqrt((r2**2).mean()):.3f} arcsec per axis, largest {np.hypot(*r2.T).max():.2f}')
s3, C3, r3, c3 = fit(old, s2); p, er = zip(*[pred(s3, C3, k) for k in dec]); dd = np.array([diff((ra[k], de[k]), q) for k, q in zip(dec, p)]); print(f'the six old nights alone (chi2 {c3:.1f} for {2 * len(old) - 6}) put DECam 2017 and 2024 off by {np.hypot(*dd[0]):.1f} and {np.hypot(*dd[-1]):.1f} arcsec, their own error {np.hypot(*er[0]):.1f} and {np.hypot(*er[-1]):.1f}')
X, V = s2[:3], s2[3:]; mu = K2 * 1.0013418; R = np.linalg.norm(X); a = 1 / (2 / R - V @ V / mu); h = np.cross(X, V); e = np.linalg.norm(np.cross(V, h) / mu - X / R); ob = math.radians(23.4392911); print(f'barycentric a {a:.3f} e {e:.4f} i {math.degrees(math.acos((-h[1] * math.sin(ob) + h[2] * math.cos(ob)) / np.linalg.norm(h))):.3f}; {time.time() - T0:.0f} s')
