"""Finding tables for 2027: place, motion, error, brightness, elongation, moon. python finding.py"""
import json, numpy as np, places; from astropy.time import Time; from astropy.coordinates import get_sun, get_body, SkyCoord; import astropy.units as u
R = '../../results/archive/'; M = dict(s17=('s17_orbit8.json', 21.94, 23.5 * 22.55), p4=('peak4_orbit3.json', 22.35, 35.34 * 34.5), peak3=('peak3_orbit.json', 22.4, 42.18 * 41.5))
import eph, sys
M.update(a11=('a11_orbit_all.json', 22.20, 35.44 * 34.6), a5=('a5_orbit_decam.json', 22.13, 45.55 * 44.6)); M = {k: v for k, v in M.items() if (k in sys.argv[1:] if len(sys.argv) > 1 else k in ('s17', 'p4', 'peak3'))}     # a11, a5 only when named
for n, (f, r0, rd) in M.items():
    o = json.load(open(R + f)); T = Time('2027-01-01').jd + np.arange(0, 365, 5.); P = places.places(o, [(t, '568') for t in T], n=200); Q = places.places(o, [(t + 1 / 24, '568') for t in T], n=2); F = eph.integrate(np.array([o['state']]), o['epoch'], T.min() - 5, T.max() + 5); a, d, D, r = eph.sky(F, T, '568', True); D, r = np.ravel(D), np.ravel(r); t = Time(T, format='jd'); c = SkyCoord([p['ra'] for p in P], [p['dec'] for p in P], unit='deg'); sun = get_sun(t); se = SkyCoord(sun.ra, sun.dec).separation(c).deg; mo = get_body('moon', t); m = SkyCoord(mo.ra, mo.dec); ms = m.separation(c).deg; ill = (1 - np.cos(np.radians(SkyCoord(sun.ra, sun.dec).separation(m).deg))) / 2
    with open(R + n + '_finding_2027.csv', 'w') as g:
        g.write('utc,ra_deg,dec_deg,ra_hms,dec_dms,motion_E_arcsec_per_h,motion_N_arcsec_per_h,error_axis1_arcsec,error_axis2_arcsec,r_mag,dist_sun_au,dist_earth_au,sun_angle_deg,moon_angle_deg,moon_lit\n')
        for i, p in enumerate(P):
            mv = ((Q[i]['ra'] - p['ra']) * np.cos(np.radians(p['dec'])) * 3600, (Q[i]['dec'] - p['dec']) * 3600); g.write(f"{t[i].iso[:16]},{p['ra']:.5f},{p['dec']:.5f},{c[i].ra.to_string(u.hour, sep=':', precision=2, pad=True)},{c[i].dec.to_string(sep=':', precision=1, alwayssign=True, pad=True)},{mv[0]:.2f},{mv[1]:.2f},{p['axes'][0]:.2f},{p['axes'][1]:.2f},{'' if r0 is None else '%.1f' % (r0 + 5 * np.log10(D[i] * r[i] / rd))},{r[i]:.2f},{D[i]:.2f},{se[i]:.0f},{ms[i]:.0f},{ill[i]:.2f}\n")
    print(n); print(''.join(open(R + n + '_finding_2027.csv').readlines()[:1] + open(R + n + '_finding_2027.csv').readlines()[1::18]))
