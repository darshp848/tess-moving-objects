"""Claim 2: record's orbit seen from TESS against the Sector 6 track. Also Horizons place of C/2026 X1 in 2019 (claim 1)."""
import json, glob, numpy as np, orb, urllib.request, urllib.parse
tr = None
for f in sorted(glob.glob('/home/user/tess-moving-objects/results/part-c/s0006_1_2*known*.json')):
    d = json.load(open(f))
    for h in d.get('fwd', []):
        if abs(h['x'] - 548.0) < 2 and abs(h['y'] - 1259.1) < 2: tr = h['track']; print(f.split('/')[-1], {k: v for k, v in h.items() if k != 'track'})
s = json.load(open('/root/work/rev2/s18_state.json')); T = orb.Traj(np.array(s['X']), s['jd0'], 2458400., 2458560.); o = orb.tess_obs(tr, 10.); jd = np.array([x[0] for x in o]); O = np.array([x[1] for x in o]); ra, de, r = T.sky(jd, O)
print('track minus record orbit, arcsec (E, N):', [(round(float((tr['ra'][k] - ra[k, 0]) * np.cos(np.radians(de[k, 0])) * 3600), 1), round(float((tr['dec'][k] - de[k, 0]) * 3600), 1)) for k in range(len(jd))], 'r %.2f' % r[4, 0])
q = dict(format='text', COMMAND="'DES=C/2026 X1'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'807'", TLIST="'2458530.6068','2458189.754','2461399.5'", QUANTITIES="'1,20'", CSV_FORMAT="'YES'")
try:
    t = urllib.request.urlopen(urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), headers={'User-Agent': 'astro-review-client'}), timeout=60).read().decode(); print(t[t.index('$$SOE'):t.index('$$EOE')] if '$$SOE' in t else t[-600:])
except Exception as e: print('Horizons failed', str(e)[:100])
