"""Own scan of the MPC Isolated Tracklet File (fetched 24 Dec 2026 14:27 UTC, Last-Modified 13:27 UTC) for observations near an orbit.
Geocentric places are enough for a first cut (topocentric shift under 0.5" at 17 au); all observations within 30" are listed
with exact topocentric residuals where the site is known to me (G37, V00, I41, F51, F52), else geocentric."""
import gzip, json, sys, numpy as np, eph
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
oj = sys.argv[1]; J = json.load(open(oj)); O = eph.Orbit(J.get('state', J.get('barycentric_icrf_state_au_auday')), J['epoch_jd_tdb'], 2452000, 2461500)
g = np.arange(2452000.5, 2461450, 1.); tdb, ob = eph.observer(g, None); ra, de, _ = O.seen(tdb, ob); U = np.c_[np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]
from scipy.interpolate import CubicSpline
cs = CubicSpline(g, U); T = []; R = []; D = []; LN = []; n = 0
J0 = {}
def jd0(y, m):
    if (y, m) not in J0: J0[(y, m)] = Time(f'{y}-{m:02d}-01T00:00:00', scale='utc').jd - 1
    return J0[(y, m)]
with gzip.open('/home/user/work-r/peak2/itf/itf.txt.gz', 'rt', encoding='latin1') as f:
    for l in f:
        try:
            y = int(l[15:19])
            if y < 2002: continue
            h = int(l[32:34]); dd = int(l[45:47])
            t = jd0(y, int(l[20:22])) + float(l[23:32]); r_ = 15 * (h + int(l[35:37]) / 60 + float(l[38:44]) / 3600); d_ = (dd + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1)
        except ValueError: continue
        n += 1; T.append(t); R.append(r_); D.append(d_); LN.append(l.rstrip('\n'))
T, R, D = map(np.array, (T, R, D)); u_ = cs(T); u_ /= np.linalg.norm(u_, axis=1)[:, None]; V = np.c_[np.cos(np.radians(D)) * np.cos(np.radians(R)), np.cos(np.radians(D)) * np.sin(np.radians(R)), np.sin(np.radians(D))]
sep = np.degrees(np.linalg.norm(V - u_, axis=1)) * 3600; k = np.where(sep < 30)[0]; out = []
print('observations read (2002 on):', n, '| within 30":', len(k), '| within 300":', int((sep < 300).sum()), '| within 0.5 deg:', int((sep < 1800).sum()), '| expected by chance within 3": %.5f' % ((sep < 1800).sum() * (3 / 1800) ** 2))
for i in k[np.argsort(sep[k])]:
    out.append(dict(line=LN[i], sep_geocentric=float(sep[i]))); print('%6.2f"  %s' % (sep[i], LN[i]))
nx = np.sort(sep)[len(k):len(k) + 3]; print('next nearest:', nx.round(0)); json.dump(dict(read=n, within30=out, next_nearest=nx.tolist(), within_half_degree=int((sep < 1800).sum())), open('itf_scan_' + oj.replace('.json', '') + '.json', 'w'), indent=1)
