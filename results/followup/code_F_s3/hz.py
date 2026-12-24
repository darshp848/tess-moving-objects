"""JPL Horizons astrometric positions of a known object (read-only)."""
import json, urllib.parse, urllib.request, time, numpy as np
def radec(des, mjd_utc, site='500'):
    """RA, Dec (deg, astrometric ICRF), V, delta for UTC MJDs seen from an MPC site code."""
    mjd = np.atleast_1d(mjd_utc); out = []
    for k in range(0, len(mjd), 40):
        q = dict(format='text', COMMAND=f"'DES={des};'", EPHEM_TYPE='OBSERVER', CENTER=f"'{site}'", TLIST="'" + ','.join('%.6f' % (m + 2400000.5) for m in mjd[k:k + 40]) + "'", QUANTITIES="'1,9,20'", ANG_FORMAT='DEG', OBJ_DATA='NO', CSV_FORMAT='YES')
        for a in range(5):
            try:
                r = urllib.request.urlopen(urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), headers={'User-Agent': 'research-client/1.0'}), timeout=90).read().decode()
                if '$$SOE' in r: break
            except Exception: pass
            time.sleep(2 + 2 * a)
        else: raise RuntimeError('Horizons gave no answer')
        for x in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n'):
            f = [v.strip() for v in x.split(',')]; out.append([float(f[3]), float(f[4]), float(f[5]) if f[5] not in ('n.a.', '') else np.nan, float(f[7])])
    return np.array(out)
