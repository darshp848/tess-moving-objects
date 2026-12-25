"""Reviewer check for P1: does the peak move with Saturn (as a ghost would)? Saturn's geocentric motion (astropy built-in ephemeris, no download; TESS is within 0.003 au of Earth)
against the sky motion of the P1 track in Sector 83 (cloud.json) and of the Sector 70 peak (joint orbit places, orbit_s83_s70.npz if readable). Also other peaks of S70 1-3 with P1's speed."""
import json, numpy as np
from astropy.time import Time
from astropy.coordinates import get_body, solar_system_ephemeris, GeocentricTrueEcliptic, SkyCoord
import astropy.units as u
solar_system_ephemeris.set('builtin')
P = json.load(open('/home/user/tess-moving-objects/survey-p/follow/P1/cloud.json')); T = P['tess']
def rate(c1, c2, dt): e1, e2 = c1.transform_to(GeocentricTrueEcliptic()), c2.transform_to(GeocentricTrueEcliptic()); return ((e2.lon - e1.lon).wrap_at(180 * u.deg).arcsec * np.cos(e1.lat.rad) / dt, (e2.lat - e1.lat).arcsec / dt)
out = {}
t = Time(T['jd'], format='jd'); p = SkyCoord(T['ra'], T['dec'], unit='deg'); s = get_body('saturn', t)
out['S83'] = dict(p1_rate_ecl_arcsec_day=[round(float(v), 1) for v in rate(p[0], p[2], T['jd'][2] - T['jd'][0])], saturn_rate=[round(float(v), 1) for v in rate(SkyCoord(s[0].ra, s[0].dec), SkyCoord(s[2].ra, s[2].dec), T['jd'][2] - T['jd'][0])], sep_deg=round(float(p[1].separation(SkyCoord(s[1].ra, s[1].dec)).deg), 1), saturn_dist_au=round(float(s[1].distance.au), 2))
print(out['S83'])
J = json.load(open('/home/user/tess-moving-objects/results/part-p/s0070_1_3.json')); print({k: (v if not isinstance(v, (list, dict)) else type(v).__name__) for k, v in J.items()})
H = [h for h in J['peaks']['fwd'] if h.get('good') and h['z'] >= 6.5]; sp = np.array([np.hypot(h['vx'], h['vy']) for h in H])
for h in [h for h, v in zip(H, sp) if abs(v - 10.55) < 1.0]: print('speed-like peak: z %.1f x %.0f y %.0f v %.2f %.2f known %s' % (h['z'], h['x'], h['y'], h['vx'], h['vy'], bool(h.get('known'))), {k: h[k] for k in h if k in ('halves', 'parts', 'cross', 'vet')})
json.dump(out, open('/home/user/tess-moving-objects/survey-p/follow/P1review/a_saturn.json', 'w'))
