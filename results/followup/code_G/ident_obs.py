"""Session G: does the orbit of one of our objects pass through the MPC positions of a designated object?
ident_obs.py FIT.json "2025 NA550" ["2025 NU191" ...]   FIT.json from p1_orbit.py (state, epoch). MPC positions from the MPC observations API (read-only).
Prints, for each MPC position, the offset (MPC minus our orbit) seen from Earth's centre. Same object: offsets of a few arcsec or less, with no trend larger than our orbit's error."""
import sys, json, numpy as np, requests
sys.path.insert(0, '../code_F'); import nb
from astropy.time import Time
def mpc_obs(des):
    r = requests.get('https://data.minorplanetcenter.net/api/get-obs', json={'desigs': [des], 'output_format': ['OBS80']}, headers={'User-Agent': 'research-client'}, timeout=90).json(); obs = []
    for l in r[0]['OBS80'].splitlines():
        if len(l) < 80 or l[14] in 'sSvVrR' or not l[15:19].strip().isdigit(): continue
        try:
            y, m, d = int(l[15:19]), int(l[20:22]), float(l[23:32]); t = Time(f'{y}-{m:02d}-{int(d):02d}', scale='utc').mjd + d % 1
            ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1); obs.append((t, ra, de, l[65:70].strip() + l[70], l[77:80]))
        except ValueError: pass
    return sorted(obs)
if __name__ == '__main__':
    F = json.load(open(sys.argv[1])); y = np.array(F['state']); ep = F['epoch_mjd_tdb']
    for des in sys.argv[2:]:
        o = mpc_obs(des); print(des, len(o), 'MPC positions')
        if not o: continue
        t = np.array([Time(x[0], format='mjd', scale='utc').tdb.mjd for x in o]); f = nb.integrate(y[:3], y[3:], ep, np.r_[t, ep], rtol=1e-10); a, d, D = nb.observe(f, t, nb.earth(t))
        for x, a_, d_, D_ in zip(o, a, d, D): print('   %s  %s %s  RA %.5f Dec %.5f  minus our orbit: E %+.1f N %+.1f arcsec  (our delta %.2f au)' % (Time(x[0], format='mjd').iso[:16], x[4], x[3], x[1], x[2], ((x[1] - a_ + 180) % 360 - 180) * np.cos(np.radians(x[2])) * 3600, (x[2] - d_) * 3600, D_))
