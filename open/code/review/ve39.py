"""Reviewer test 4d: is C76 the short-arc object 2025 VE39 (15 positions in 8 days, JPL)? Where the C76 orbit (TESS and seven ground places, 2023 to 2024)
puts the object in the weeks when 2025 VE39 was observed, against JPL's place of 2025 VE39 on the same dates (near its own arc JPL's place is good)."""
import sys, json, requests, numpy as np, cloud, orbfit
obs = [tuple(o[:5]) for o in json.load(open(sys.argv[1]))]; C = cloud.Cloud('C76', n=3000, span=80); f = orbfit.fit(C, obs); M = [float(x) for x in sys.argv[2:]]; W = orbfit.where(f, M, ['decam'] * len(M), n=400)
t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND="'DES=2025 VE39;'", EPHEM_TYPE="'OBSERVER'", CENTER="'W84'", TLIST="'%s'" % ' '.join('%.5f' % (m + 2400000.5) for m in M), QUANTITIES="'1,20'", ANG_FORMAT="'DEG'", EXTRA_PREC="'YES'", CSV_FORMAT="'YES'"), headers={'User-Agent': 'astro-research-client/1.0'}, timeout=50).text
for l, m, w in zip(t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n'), M, W):
    v = [x.strip() for x in l.split(',')]; ra, de = float(v[3]), float(v[4]); print('%s  2025 VE39 (JPL) %.5f %.5f delta %.2f au | C76 orbit %.5f %.5f (1 sigma %.1f x %.1f arcsec) | C76 minus 2025 VE39: %.0f E %.0f N arcsec' % (v[0][:17], ra, de, float(v[5]), w[0], w[1], w[2], w[3], (w[0] - ra) * np.cos(np.radians(de)) * 3600, (w[1] - de) * 3600))
