"""Size of each timing mistake for the peak 4 orbit: at the three TESS sectors (observer = geocentre as stand-in for TESS,
TESS is within 0.003 au of it: 1.5 s of light time) and at ZTF."""
import json, numpy as np, eph
from astropy.time import Time
J = json.load(open('../../results/followup/peak4_orbit.json')); O = eph.Orbit(J['barycentric_icrf_state_au_auday'], J['epoch_jd_tdb'], 2458200, 2461500)
def place(jd_utc, dt=0., site=None):
    tdb, ob = eph.observer(np.array([jd_utc + dt]), site); return O.seen(tdb, ob), tdb, ob
out = {}
for lab, ts, site in (('S19 mid 2019-12-11', '2019-12-11T00:00:00', None), ('S59 mid 2022-12-10', '2022-12-10T00:00:00', None), ('S73 mid 2023-12-20', '2023-12-20T00:00:00', None), ('ZTF 2021-12-01', '2021-12-01T08:00:00', eph.PALOMAR), ('ZTF 2022-09-20 (far from opposition)', '2022-09-20T11:00:00', eph.PALOMAR)):
    jd = Time(ts, scale='utc').jd; (ra, de, rho), tdb, ob = place(jd, 0, site)
    u = np.array([np.cos(np.radians(de[0])) * np.cos(np.radians(ra[0])), np.cos(np.radians(de[0])) * np.sin(np.radians(ra[0])), np.sin(np.radians(de[0]))])
    bc = float(ob[0] @ u / eph.C * 86400)                      # Roemer delay to the barycentre, seconds (BARYCORR)
    f = lambda dt_s: np.hypot(*eph.off(*place(jd, dt_s / 86400, site)[0][:2], ra, de))[0]
    d = O.pos(tdb) - ob; r1 = np.degrees(np.arctan2(d[0, 1], d[0, 0])) % 360; d1 = np.degrees(np.arcsin(d[0, 2] / np.linalg.norm(d)))
    lt = rho[0] / eph.C * 86400
    d2 = O.pos(tdb - 2 * rho / eph.C) - ob; r2 = np.degrees(np.arctan2(d2[0, 1], d2[0, 0])) % 360; dd2 = np.degrees(np.arcsin(d2[0, 2] / np.linalg.norm(d2)))
    out[lab] = dict(rate_arcsec_per_h=f(3600.), barycorr_s=bc, btjd_as_spacecraft_time_arcsec=f(bc), utc_as_tdb_69s_arcsec=f(69.2), start_as_middle_arcsec=f(15. if site is not None else 900.),
                    light_time_min=lt / 60, no_light_time_arcsec=float(np.hypot(*eph.off(r1, d1, ra, de))[0]), light_time_twice_arcsec=float(np.hypot(*eph.off(r2, dd2, ra, de))[0]),
                    geocentre_for_site_arcsec=float(np.hypot(*eph.off(*place(jd, 0, None)[0][:2], ra, de))[0]) if site is not None else None)
    out[lab] = {k: (float(v) if v is not None else None) for k, v in out[lab].items()}
    print(lab, {k: (round(v, 3) if v is not None else None) for k, v in out[lab].items()})
json.dump(out, open('t4_timing.json', 'w'), indent=1)
