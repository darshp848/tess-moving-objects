"""Night after night on one orbit, for a signal too faint for S/N 5 on single nights. Support only.
    python survey-p/follow/chain.py P4r2
Start: the orbit in NAME/cloud.json. Each step takes the unused night with the smallest predicted region (at least half usable), reads the best S/N in it, and the
share of 1000 regions of the same shape elsewhere on that map that do as well. That share is a fair test, because the night played no part in the region. Only then, if S/N is 3.5 or more
and the share 0.02 or less, the place joins the orbit for the next step. Limits fixed before the run, 25 December 2026, 03:52 UTC."""
import sys, pickle
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
nm = sys.argv[1]; SH = [float(v) for v in sys.argv[2:4]] or [0., 0.]      # control: the whole search moved by dE dN arcsec
P = json.load(open(out(nm) / 'cloud.json')); M = []
for f in sorted((fi.W / 'nights').glob(f'{nm}_0_0_*')):
    n = pickle.load(open(f, 'rb'))
    if isinstance(n, dict): M.append(n)
cloud = lambda G: tight_cloud(P, G, 3000) if len(G) >= 6 else cloud_of(dict(P, ground=G), n=3000, seed=5); rg = np.random.default_rng(1); G = list(P['ground']); rows = []
while M:
    C = cloud(G); r, d, E, N = C.places([n['jd'] for n in M], [n['archive'] for n in M]); el = [ellipse(E[:, i], N[:, i]) for i in range(len(M))]; i = int(np.argmin([a * max(b, 1) for a, b, _ in el])); n = M.pop(i); e = E[:, i] + wrap(r[i] - n['ra']) * np.cos(np.radians(n['dec'])) * 3600 + SH[0]; q = N[:, i] + (d[i] - n['dec']) * 3600 + SH[1]; m = region_mask(e, q, n['X'], n['Y']); row = dict(utc=n['utc'], archive=n['archive'], region=[round(float(v), 1) for v in el[i][:2]], depth5=n['depth5']); rows.append(row)
    if m is None or np.isfinite(n['z'][m]).mean() < .5: row['note'] = 'region off the map or under 50% usable'; continue
    z = n['z']; b = np.nanmax(z[m]); J, I = np.where(m); L = len(z); c = []; t = 0
    while len(c) < 1000 and t < 60000:
        t += 1; a = rg.integers(-J.min(), L - J.max()); o = rg.integers(-I.min(), L - I.max())
        if abs(a) * n['step'] < 8 and abs(o) * n['step'] < 8: continue
        v = z[J + a, I + o]
        if np.isfinite(v).mean() >= .7: c.append(np.nanmax(v))
    c = np.array(c); k = np.nanargmax(np.where(m, z, np.nan)); y, x = np.unravel_index(k, m.shape); p = (1 + (c >= b).sum()) / (1 + len(c)); row.update(sn=round(float(b), 2), G=round(float(22 - 2.5 * np.log10(max(n['f'][y, x], 1e-6))), 2), share_as_good=round(float(p), 4), usable=round(float(np.isfinite(z[m]).mean()), 2), joined=bool(b >= 3.5 and p <= .02))
    if row['joined']: G.append(dict(place_of(n, dict(E=float(n['X'][0, x]), N=float(n['Y'][y, 0]), sig=float(np.hypot(n['fwhm'] / 2.355 * 1.414 / b, .4))), SH), sn=float(b)))
    if not any(SH): log(row)
from scipy.stats import chi2
p = [q['share_as_good'] for q in rows if 'share_as_good' in q]; F = float(chi2.sf(-2 * np.log(p).sum(), 2 * len(p))); C = cloud(G); el = C.tess_form(P['V'])['el']; fit = one_orbit(P, tess_set(P), G); R = dict(when=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), note=__doc__, steps=rows, nights_tested=len(p), combined_chance=F, orbit={q: np.percentile(el[q], [2.5, 50, 97.5]).round(3).tolist() for q in ('a', 'e', 'i', 'q', 'r')}, fit=dict(p=fit['p'], chi2=fit['chi2'], residuals=fit['res']), ground=G)
any(SH) or dump(out(nm) / 'chain.json', R); print('shift', SH, 'joined', sum(q.get('joined', False) for q in rows), 'of', len(p), 'S/N 5 or more:', sum(q.get('sn', 0) >= 5 for q in rows), 'combined chance %.2g' % F, *(['orbit', R['orbit'], 'fit', R['fit']] if not any(SH) else []), flush=True)
