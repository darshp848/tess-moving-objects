import json, numpy as np, orb
from astropy.time import Time
S = json.load(open('/home/user/tess-moving-objects/results/followup/peak2_years.json'))['all']
fA = orb.integrate(np.array(S['barycentric_icrf_state']), S['epoch_jd_tdb'], 2458150., 2461500.)
B = json.load(open('orbitB.json')); fB = orb.integrate(np.array(B['state']), B['epoch_jd_tdb'], 2458150., 2461500.)
for d in ['2018-11-15', '2019-11-15', '2020-11-15', '2021-11-15', '2022-11-15', '2023-11-15', '2024-11-15', '2025-02-15', '2025-10-15', '2025-11-15', '2025-12-15', '2026-01-15', '2026-02-15', '2026-03-15', '2026-09-15', '2026-10-15', '2026-11-15', '2026-12-15', '2026-12-25']:
    jd = Time(d + 'T08:00:00', scale='utc').jd; a = orb.radec(fA, [jd], 'I41'); b = orb.radec(fB, [jd], 'I41')
    print(f"{d} 08:00 UTC I41  B: {b[0][0]:.5f} {b[1][0]:+.5f}   A: {a[0][0]:.5f} {a[1][0]:+.5f}   B-A: E {(b[0][0]-a[0][0])*np.cos(np.radians(b[1][0]))*3600:+.2f} N {(b[1][0]-a[1][0])*3600:+.2f} arcsec  delta {b[2][0]:.3f} au")
