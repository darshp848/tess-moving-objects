"""Check two counts by the checker with JPL's public database (one small query, two-body positions):
known Centaurs at 7 to 22 au on 1 July 2019 by brightness: how many go round backwards or too fast, how many are recent finds.
Also the apparent speed of a circular orbit at 10 au opposite the Sun and at 45 degrees from it."""
import json, math, re, sys, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
GM = 0.01720209895 ** 2
u = 'https://ssd-api.jpl.nasa.gov/sbdb_query.api?' + urllib.parse.urlencode({'fields': 'full_name,pdes,epoch,e,a,q,i,om,w,ma,H', 'sb-class': 'CEN', 'full-prec': 'true'})
d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=50))
F = d['fields']; print('Centaurs in the JPL list:', len(d['data'])); JD = 2458665.5


def pos(a, e, i, om, w, M):
    E = M + e * math.sin(M)
    for _ in range(60): E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    x, y = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E); n = math.sqrt(GM / a ** 3); r = a * (1 - e * math.cos(E))
    vx, vy = -a * a * n / r * math.sin(E), a * a * n / r * math.sqrt(1 - e * e) * math.cos(E)
    vt = (x * vy - y * vx) / r
    return r, vt / math.sqrt(GM / r)                       # distance, transverse speed over circular speed


rows = []
for z in d['data']:
    o = dict(zip(F, z))
    if None in (o['H'], o['e'], o['a'], o['ma']): continue
    a, e, H = float(o['a']), float(o['e']), float(o['H']); M = math.radians(float(o['ma'])) + math.sqrt(GM / a ** 3) * (JD - float(o['epoch']))
    r, f = pos(a, e, 0, 0, 0, math.remainder(M, 2 * math.pi)); V = H + 5 * math.log10(r * (r - 1)) if r > 1 else 99
    y = re.search(r'(?<!\d)((?:19|20)\d\d) [A-Z]{2}', o['full_name']); rows.append((V, r, f, float(o['i']), int(y.group(1)) if y else None, o['full_name'].strip()))
for lim in (20.5, 21.5):
    S = [x for x in rows if x[0] < lim and 7 <= x[1] <= 22]
    back = [x for x in S if x[3] > 90]; fast = [x for x in S if x[3] <= 90 and x[2] > 1.265]; new = [x for x in S if x[4] and x[4] >= 2020]
    print(f'V < {lim}: {len(S)} known; backwards {len(back)} {[x[5] for x in back]}; too fast {len(fast)} {[x[5] for x in fast]}; found in 2020 or later {len(new)} {[(x[5], round(x[0], 1)) for x in new]}')

k = 206265 * 3600 / 1.495978707e8; r = 10.; ve, vo = 29.78, 29.78 / math.sqrt(r)
for el in (180, 135, 90, 45):
    s = math.sin(math.radians(el)); c = math.cos(math.radians(el)); D = c + math.sqrt(c * c + r * r - 1)    # observer distance
    ph = math.asin(s / r)                                                                              # angle Sun-object-observer
    print(f'10 au, {el} deg from the Sun: {abs(vo * math.cos(ph) + ve * c) * k / D:.1f} arcsec/h')
