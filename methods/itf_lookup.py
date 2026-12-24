"""Unlinked MPC observations on a known orbit. python -m methods.itf_lookup STATE.json   (barycentric_icrf_state, epoch_jd_tdb, optional under 'all')
Uses /home/user/itf/obs.npz made by methods.itf build. Lists everything within 60 arcsec, with the motion inside each tracklet
against the orbit's, and counts how many unrelated observations lie as near by chance."""
import search, json, sys, numpy as np
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
from search import orbit, known
SITES = dict(G37=(-111.4223, 34.7443, 2361), V00=(-111.6004, 31.9629, 2071), F51=(-156.2559, 20.7071, 3055), F52=(-156.2559, 20.7071, 3055), G96=(-110.7893, 32.4428, 2790), I41=(-116.8650, 33.3563, 1712), T09=(-155.4761, 19.8255, 4139), W84=(-70.8065, -30.1691, 2215))


def place(O, mjd, code):
    t = Time(mjd, format='mjd', scale='utc'); jd = t.tdb.jd; ob = (known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU
    if code in SITES: s = SITES[code]; ob = ob + EarthLocation.from_geodetic(s[0] * u.deg, s[1] * u.deg, s[2] * u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
    r, d = known.unit2sky(O.seen(jd, ob)[0]); return float(np.ravel(r)[0]), float(np.ravel(d)[0])


def main(state, epoch):
    O = orbit.Orbits(np.array(state)[None], np.array([epoch]), 2458000., 2461500., h=4.); Z = np.load('/home/user/itf/obs.npz'); g = np.arange(58010, 61395, .5); P = np.array([known.sky2unit(*place(O, t, '')) for t in g]).T; m = Z['mjd']; k = np.where((m > 58020) & (m < 61390))[0]; p = np.stack([np.interp(m[k], g, P[i]) for i in range(3)]); s = np.degrees(np.linalg.norm(known.sky2unit(Z['ra'][k], Z['dec'][k]) - p / np.linalg.norm(p, axis=0), axis=0)) * 3600
    print('observations', len(k), 'within 60 arcsec', (s < 60).sum(), '; within 60 to 1800 arcsec', ((s >= 60) & (s < 1800)).sum(), '-> expected by chance within 3 arcsec %.5f' % (((s >= 60) & (s < 1800)).sum() / (1800**2 - 60**2) * 9)); out = []
    for t in np.unique(Z['trk'][k[s < 60]]):
        for c in np.unique(Z['obs'][k[(s < 60) & (Z['trk'][k] == t)]]):
            q = np.where((Z['trk'] == t) & (Z['obs'] == c))[0]; q = q[np.argsort(m[q])]; e = []
            for j in q: r, d = place(O, m[j], c.decode()); e.append((((Z['ra'][j] - r + 180) % 360 - 180) * np.cos(np.radians(d)) * 3600, (Z['dec'][j] - d) * 3600)); 
            a, b = place(O, m[q[0]], c.decode()), place(O, m[q[-1]], c.decode()); h = (m[q[-1]] - m[q[0]]) * 24; cd = np.cos(np.radians(a[1])); mo = lambda r0, d0, r1, d1: (round((r1 - r0) * cd * 3600 / h, 3), round((d1 - d0) * 3600 / h, 3)) if h > 0 else None
            print(t.decode(), c.decode(), Time(m[q[0]], format='mjd').iso[:16], 'n', len(q), 'over %.2f h' % h, 'mag', Z['mag'][q].tolist(), Z['band'][q[0]].decode()); print('   observed minus orbit, arcsec (E, N):', [(round(float(x), 2), round(float(y), 2)) for x, y in e]); print('   motion, arcsec/h (E, N): observed', mo(Z['ra'][q[0]], Z['dec'][q[0]], Z['ra'][q[-1]], Z['dec'][q[-1]]), 'orbit', mo(*a, *b)); out += [(float(m[j]), float(Z['ra'][j]), float(Z['dec'][j]), c.decode()) for j in q]
    return O, out


if __name__ == '__main__': r = json.load(open(sys.argv[1])); r = r.get('all', r); main(r['barycentric_icrf_state'] if 'barycentric_icrf_state' in r else r['barycentric_icrf_state_au_auday'], r['epoch_jd_tdb'])
