# rate and direction (seen from TESS) of the slowest bright bodies near Sector 3 camera 1, against the peak: -352.5, -70.7 arcsec/day
import sys, numpy as np; sys.path.insert(0, '.')
import archives as A
ts = np.linspace(58381.56, 58408.85, 9); px, py = -352.5, -70.7; pr = np.hypot(px, py)
for n in ('799', '899', '46', '105', '674', '346', '569', '248', '951', '485', '63', 'DES=C/2012 F3;CAP'):
    try:
        import requests
        j = A.jpl_radec(n, ts, '500@-95') if n not in ('799', '899') else None
        if j is None:
            q = dict(format='json', COMMAND=f"'{n}'", EPHEM_TYPE="'OBSERVER'", CENTER="'500@-95'", QUANTITIES="'1,9'", TLIST="'" + ' '.join(f'{m + 2400000.5:.5f}' for m in ts) + "'", TLIST_TYPE="'JD'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'")
            s = A.get('https://ssd.jpl.nasa.gov/api/horizons.api', q).json()['result']; j = np.array([[float(l.split(',')[3]), float(l.split(',')[4]), 0, 0, float(l.split(',')[5])] for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
        k = np.polyfit(ts - ts.mean(), np.c_[(j[:, 0] - j[4, 0]) * np.cos(np.radians(j[4, 1])), j[:, 1] - j[4, 1]] * 3600, 1)[0]; r = np.hypot(*k); sg = np.dot(k, [px, py]) / r / pr
        print(n, 'V', j[4, 4], 'RA Dec', j[4, :2].round(2), 'rate "/day', k.round(1), 'speed ratio peak/body %.2f' % (pr / r), 'angle between %.1f deg' % np.degrees(np.arccos(np.clip(sg, -1, 1))))
    except Exception as e: print(n, str(e)[:150])
