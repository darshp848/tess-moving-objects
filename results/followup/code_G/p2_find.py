"""Find every exposure in the Legacy Surveys viewer that holds the orbit's place at its own time. Names only, no pixels.
Nights come from all exposure lists seen so far plus those the viewer shows at each predicted place. p2_find.py fit.json out.json"""
import sys, json, glob, re, numpy as np, p2_lib as L, p2_orb as O
from astropy.time import Time
f = json.load(open(sys.argv[1])); y = np.array(f['state']); F = O.Fit([], f['t0'])
def mjd_of(i): m = re.search(r'c4d_(\d\d)(\d\d)(\d\d)_(\d\d)(\d\d)(\d\d)', i).groups(); return Time('20%s-%s-%sT%s:%s:%s' % m, scale='utc').mjd
def place(mj): s = F.sky(y, [float(O.tdb_of_utc(mj))], [O.ctio(mj)])[0]; return O.radec(s)
names = set()
for g in glob.glob(L.W + 'lst_*.json'): names |= set(json.load(open(g)))
seen = {}; todo = sorted(names); done = set()
while todo:
    i = todo.pop(0)
    if i in done: continue
    done.add(i); mj = mjd_of(i) + 45 / 86400; ra, de = place(mj)
    try: Ls = L.lst(ra, de)
    except Exception as e: print(i, 'list failed', str(e)[:60]); continue
    for j, v in Ls.items():
        if j not in done and j not in todo and abs(mjd_of(j) - mj) < 3: todo.append(j)     # same run of nights: try them too
        if L.same(j, i): seen[i] = dict(im=i, layer=v[0], ccd=v[1], band=v[2], mjd=mj, ra=ra, dec=de)
out = sorted(seen.values(), key=lambda r: r['mjd']); json.dump(out, open(sys.argv[2], 'w'))
for r in out: print(r['im'], r['band'], r['ccd'], '%.4f %.5f %.5f' % (r['mjd'], r['ra'], r['dec']))
print(len(done), 'exposures tried,', len(out), 'hold the place')
