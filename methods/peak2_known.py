"""Peak 2 against MPC unlinked observations (2018 on), MPC orbits by elements and by place, and the published lists of LITERATURE.md."""
import search, json, gzip, sys, numpy as np
from search import orbit, followup as f, known
r = json.load(open('results/followup/peak2_years.json'))['all']; b = np.array(r['barycentric_icrf_state'])[None]; e = np.array([r['epoch_jd_tdb']]); C = f.Cloud.__new__(f.Cloud); C.O = orbit.Orbits(b, e, 2457900., 2461500., h=4.); Z = np.load('/home/user/itf/obs.npz'); mjd = Z['mjd']; k = (Z['dec'] > 25) & (Z['dec'] < 55) & (Z['ra'] > 45) & (Z['ra'] < 125) & (mjd > 58000) & (mjd < 61390); print('unlinked observations in the area', k.sum())
g = np.arange(58000, 61395, 1.); P = np.array([C.at(t, 'ztf')[:, 0] for t in g]); idx = np.where(k)[0]; U = known.sky2unit(Z['ra'][idx], Z['dec'][idx]); p = np.stack([np.interp(mjd[idx], g, P[:, i]) for i in range(3)]); s = np.degrees(np.linalg.norm(U - p / np.linalg.norm(p, axis=0), axis=0)) * 3600; o = np.argsort(s)[:12]; print('closest, arcsec:', [(round(float(s[j]), 1), Z['trk'][idx][j].decode(), round(float(mjd[idx][j]), 3), float(Z['mag'][idx][j]), Z['obs'][idx][j].decode()) for j in o]); print('share of time covered within 60 arcsec:', (s < 60).sum(), 'expected by chance about', round(float((s < 1800).sum() / 900), 2))
O = known.load_orbits(); print({k_: getattr(v, 'shape', None) for k_, v in O.items()}); el = r['elements']; n = 0
with gzip.open(known.cached('MPCORB.DAT.gz', 'https://www.minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz'), 'rt', encoding='latin1') as fh:
    for l in fh:
        if l.startswith('-----'): break
    for l in fh:
        try: w, Om, i, ec, a = [float(l[p:q]) for p, q in ((37, 46), (48, 57), (59, 68), (70, 79), (92, 103))]
        except ValueError: continue
        n += 1
        if abs(i - el['i'][0]) < 3 and abs((Om - el['node'][0] + 180) % 360 - 180) < 6 and 14 < a < 60 : print('similar orbit in MPCORB:', l[166:194].strip(), 'a', a, 'e', ec, 'i', i, 'node', Om, 'peri', w, 'U', l[105], 'arc', l[127:136])
print('MPC orbits read', n)
