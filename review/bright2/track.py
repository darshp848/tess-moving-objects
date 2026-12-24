"""Tracks of the two peaks as given (seen from TESS), interpolated: quadratic inside the sector, straight line outside."""
import numpy as np
from astropy.time import Time
TR = {'S1': [('2018-07-25T19:30:00', 330.2579, -40.3450), ('2018-08-08T18:00:00', 329.4109, -40.7916), ('2018-08-17T19:30:00', 328.8121, -41.0207)],
      'S29': [('2020-08-26T17:39:00', 354.0596, -35.2861), ('2020-09-08T20:12:00', 353.2955, -35.6046), ('2020-09-21T17:39:00', 352.4972, -35.8047)]}
def model(name):
    t = np.array([Time(a, scale='utc').mjd for a, _, _ in TR[name]]); ra = np.array([b for _, b, _ in TR[name]]); de = np.array([c for _, _, c in TR[name]])
    pr = np.polyfit(t - t[1], ra, 2); pd = np.polyfit(t - t[1], de, 2); dr = np.polyder(pr); dd = np.polyder(pd)
    def place(mjd):
        """RA, Dec (deg), search radius (arcsec), rate (arcsec/day east, north)"""
        x = np.clip(mjd, t[0], t[2]) - t[1]; out = mjd - np.clip(mjd, t[0], t[2])
        r = np.polyval(pr, x) + np.polyval(dr, x) * out; d = np.polyval(pd, x) + np.polyval(dd, x) * out
        return float(r), float(d), 90.0 + 30.0 * abs(float(out)), (float(np.polyval(dr, x) * np.cos(np.radians(d)) * 3600), float(np.polyval(dd, x) * 3600))
    return place, t
