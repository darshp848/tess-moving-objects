import json, numpy as np, orb
S = json.load(open('/home/user/tess-moving-objects/results/followup/peak2_years.json'))['all']
st = np.array(S['barycentric_icrf_state']); t0 = S['epoch_jd_tdb']
print(orb.elements(st, t0))
f = orb.integrate(st, t0, 2458300., 2461500.)
O = json.load(open('/home/user/tess-moving-objects/results/followup/peak2_itf.json'))['observations']
res = []
for o in O:
    jd = orb.parse_mpc_date(o['utc']); ra, de = orb.sex(o['ra'], o['dec'])
    r, d, rho = orb.radec(f, jd, o['site'])
    dx = (ra - r[0]) * np.cos(np.radians(de)) * 3600; dy = (de - d[0]) * 3600
    print(o['tracklet'], o['site'], f'{jd:.5f} O-C E {dx:+.2f} N {dy:+.2f}  delta {rho[0]:.3f}'); res.append((jd, dx, dy))
# rates
for nm in ('LA10352', 'C1M26YP'):
    q = [(orb.parse_mpc_date(o['utc']), *orb.sex(o['ra'], o['dec'])) for o in O if o['tracklet'] == nm]; q = np.array(q); site = [o['site'] for o in O if o['tracklet'] == nm][0]
    T = (q[:, 0] - q[0, 0]) * 24; pa = np.polyfit(T, q[:, 1] * np.cos(np.radians(q[0, 2])) * 3600, 1)[0]; pd = np.polyfit(T, q[:, 2] * 3600, 1)[0]
    r, d, _ = orb.radec(f, q[[0, -1], 0], site); print(nm, 'obs rate "/h', round(pa, 3), round(pd, 3), 'orbit', round((r[1] - r[0]) * np.cos(np.radians(d[0])) * 3600 / T[-1], 3), round((d[1] - d[0]) * 3600 / T[-1], 3))
