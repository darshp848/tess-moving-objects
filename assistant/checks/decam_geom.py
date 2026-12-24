"""Is the predicted place on a DECam chip? Offline, from the nominal layout: rows of 7 6 6 5 4 3 chips on each side of the centre, chips
0.2992 x 0.1496 deg, row pitch 0.1647, column pitch 0.3106 deg. Tested on the 11 images that are known to show the object.
Pointing centres are the archive's; expect about 0.01 deg of slack, so 'edge' means undecided."""
import json, math, sys
sys.stdout.reconfigure(encoding='utf-8'); S = r'.'
s = open(S + r'\arch_search.py', encoding='utf-8').read(); exec(s[:s.index("API = 'https")])
H = json.load(open(S + r'\arch_hits_decam.json')); W = {o['utc_mid'][:19]: o for o in J['observations'] if o['obscode'] == 'W84'}
def margin(dx, dy):
    b = -9
    for k, n in enumerate((7, 6, 6, 5, 4, 3)):
        for c in range(n):
            x0 = (c - (n - 1) / 2) * .3106; b = max(b, min(.1496 - abs(dx - x0), .0748 - abs(abs(dy) - (k + .5) * .1647)))
    return b
for k, h in sorted(H.items(), key=lambda z: z[0].split('|')[1]):
    t = k.split('|')[1]
    if not h['s'] or h['s'] < 20 or 'instcal' not in h['types']: continue
    near = min(W, key=lambda q: abs((U(q) - U(t)).total_seconds())); o = W[near]; p = places(D, jd(U(o['utc_mid']))); q = at(U(t))
    dx = h['dx'] + (o['ra_deg'] - p[0][0]) * math.cos(math.radians(q[1])); dy = h['dy'] + o['dec_deg'] - p[1][0]; m = margin(dx, dy)
    print('KNOWN' if any(abs((U(w) - U(t)).total_seconds()) < 5 for w in W) else '     ', t, h['f'][:1], h['s'], 's  offset', round(dx, 3), round(dy, 3), ' margin', round(m * 3600), 'arcsec ->', 'on a chip' if m > .012 else 'off' if m < -.012 else 'edge')
