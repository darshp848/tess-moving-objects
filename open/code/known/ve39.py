"""C76 against 2025 VE39: JPL Horizons places of 2025 VE39 (geocentre) on its own dates and in September 2024, and the orbit of C76 there. ve39.py KNOWNDIR TRACKS.json WORKDIR"""
import sys; from tight import *
o = orbit_of('C76', 'A35'); print(o['fit'])
for m in (2460557.62, 2460995.7, 2460999.7, 2461003.0):
    q = dict(format='json', COMMAND="'DES=2025 VE39;'", CENTER="'500@399'", EPHEM_TYPE="'OBSERVER'", TLIST=f"'{m:.4f}'", QUANTITIES="'1,3,9,20,36'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'", OBJ_DATA="'NO'")
    for k in range(4):
        try: J = json.load(urllib.request.urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), timeout=60)); break
        except OSError: time.sleep(4 + 4 * k)
    l = J['result'].split('$$SOE')[1].split('$$EOE')[0].strip(); v = l.split(','); t = np.array([m + UT, m + UT + .1]); c, u = where(o, t, A.earth(t)); ra, de = np.degrees(np.arctan2(c[:, 1], c[:, 0])) % 360, np.degrees(np.arcsin(c[:, 2])); mo = unit2(c[None, :1], c[None, 1:])[0, 0] / 2.4
    print(l, '| C76 %.5f %.5f motion "/h %.2f %.2f | apart %.1f arcmin' % (ra[0], de[0], *mo, np.linalg.norm(c[0] - A.uv(float(v[3]), float(v[4]))) * AS / 60), flush=True)
