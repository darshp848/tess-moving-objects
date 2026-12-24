"""The seven unlinked MPC observations the methods session found (copied as itf_from_methods.json), against an orbit with my
ephemeris. Sites: G37 Lowell Discovery Telescope (lon -111.4223, lat 34.7443, 2360 m), V00 Bok, Kitt Peak (-111.6004, 31.9629, 2071 m);
site coordinates typed from memory, good to a km (1 km is 0.01" at 17 au)."""
import json, sys, numpy as np, eph
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
SITE = dict(G37=EarthLocation.from_geodetic(-111.4223 * u.deg, 34.7443 * u.deg, 2360 * u.m), V00=EarthLocation.from_geodetic(-111.6004 * u.deg, 31.9629 * u.deg, 2071 * u.m))
oj = sys.argv[1]; J = json.load(open(oj)); O = eph.Orbit(J.get('state', J.get('barycentric_icrf_state_au_auday')), J['epoch_jd_tdb'], 2458800, 2461200); out = []
for o in json.load(open('itf_from_methods.json'))['observations']:
    y, m, d = o['utc'].split(); jd = Time(f'{y}-{m}-{int(float(d)):02d}T00:00:00', scale='utc').jd + float(d) % 1
    h, mi, s = map(float, o['ra'].split()); ra = 15 * (h + mi / 60 + s / 3600); dd, dm, ds = map(float, o['dec'].replace('+', '').split()); de = dd + dm / 60 + ds / 3600
    tdb, ob = eph.observer(np.array([jd]), SITE[o['site']]); r, dc, _ = O.seen(tdb, ob); e, n = eph.off(np.array([ra]), np.array([de]), r, dc); out.append(dict(o, dE=float(e[0]), dN=float(n[0]))); print(o['site'], o['utc'], 'observed minus orbit: E %+.2f N %+.2f arcsec' % (e[0], n[0]))
json.dump(out, open('itf_check_' + oj.replace('.json', '') + '.json', 'w'), indent=1)
