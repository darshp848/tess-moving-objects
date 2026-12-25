"""Distance of every listed SMOKA exposure from the predicted place of A13 at that date."""
import glob, re, json, html, numpy as np; from collections import Counter; from astropy.time import Time; from astropy.coordinates import SkyCoord
import smoka as s
OB = __import__('os').environ.get('OBJ', 'A13').lower(); out = []; c = Counter()
for f in sorted(glob.glob(f'/tmp/w/{OB}/smoka_2*.html')):
    for l in html.unescape(re.sub(r'<[^>]*>', '', open(f).read())).splitlines():
        m = re.match(r'(\S+)\s+(20\d\d-\d\d-\d\d)\s+(.*?)\s+(\d\d:\d\d:[\d.]+)\s+([+-]\d\d:\d\d:[\d.]+)\s+(\d\d:\d\d:[\d.]+)\s+([\d.]+)', l)
        if not m: continue
        i, d, mid, r, e, u, x = m.groups(); t = Time(f'{d}T{u}').mjd; h = SkyCoord(r, e, unit=('hourangle', 'deg')); a, b = np.interp(t, s.T, s.ra), np.interp(t, s.T, s.de); sep = float(np.hypot((h.ra.deg-a)*np.cos(np.radians(b)), h.dec.deg-b)); c[i[:3], d[:4]] += 1; out.append((round(sep, 3), i, d, u, x, mid, i[:3], sep < s.RAD.get(i[:3], .2)))
out.sort(); json.dump(out, open(f'/tmp/w/{OB}/smoka.json', 'w'), indent=0)
print(c); print('inside camera radius:', sum(q[-1] for q in out)); [print(q) for q in out if q[-1]][:40]
for k in ('SUP', 'HSC', 'KWF'): print(k, [q[:6] for q in out if q[6] == k][:4])
