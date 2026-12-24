"""Step 4a: which TESS sectors cover the two-sector orbit. Uses samples of the joint fit; Earth-centre observer (TESS offset is under 2 px at this distance)."""
import json, numpy as np, orb, warnings
from astropy.io import fits; from astropy.wcs import WCS
warnings.filterwarnings('ignore')
fp = json.load(open(orb.D + 'footprints.json')); f2 = json.load(open('fit2.json')); t0 = f2['t0']
S = np.load(orb.D + 'samples_joint.npy'); rng = np.random.default_rng(1); S = S[rng.choice(len(S), 1500, replace=False)]
d11 = orb.load_normal(11); obs0 = orb.Obs(d11['geo'])(np.array([t0]))[0]
par = np.vstack([f2['par'], S[:, :6]])
def ext_header(raw):
    b = raw.encode('ascii', 'replace'); ends = [p for p in range(0, len(b) - 2880 + 1, 2880) if any(b[p + k:p + k + 8] == b'END     ' for k in range(0, 2880, 80))]
    return fits.Header.fromstring(b[ends[0] + 2880:ends[1] + 2880].decode('ascii'))
H = {}
tmin, tmax = 1e9, -1e9
for sec, dd in fp.items():
    for key, v in dd.items():
        try: h = ext_header(v['raw'])
        except Exception as e: continue
        H[key] = h; tm = (h['TSTART'] + h['TSTOP']) / 2; tmin = min(tmin, tm); tmax = max(tmax, tm)
print('headers', len(H), 'BTJD', tmin, tmax)
P = orb.Prop(t0, tmin - 5, tmax + 5, h=4.0).run(orb.state_from(par, t0, obs0))
rows = []
for key, h in H.items():
    sec, cam, ccd, wh = key.split('_'); tm = (h['TSTART'] + h['TSTOP']) / 2
    ra, dec, dist, rh = P.observe(np.array([tm]), orb.earth(np.array([tm])))
    # quick reject by angular distance to the CCD centre
    w = WCS(h); c = w.all_pix2world([[1068, 1024]], 0)[0]
    sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(dec[0, 0])) * np.sin(np.radians(c[1])) + np.cos(np.radians(dec[0, 0])) * np.cos(np.radians(c[1])) * np.cos(np.radians(ra[0, 0] - c[0])), -1, 1)))
    if sep > 12: continue
    xy = w.all_world2pix(np.c_[ra[0], dec[0]], 0, quiet=True)
    ins = (xy[:, 0] > 54) & (xy[:, 0] < 2082) & (xy[:, 1] > 10) & (xy[:, 1] < 2038)
    rows.append(dict(sector=int(sec), cam=int(cam), ccd=int(ccd), when=wh, btjd=float(tm), frac_on=float(ins.mean()), x_best=float(xy[0, 0] - 44), y_best=float(xy[0, 1]), x_p=[float(v) - 44 for v in np.percentile(xy[1:, 0], [0.5, 50, 99.5])], y_p=[float(v) for v in np.percentile(xy[1:, 1], [0.5, 50, 99.5])],
                     delta=float(dist[0, 0]), r=float(rh[0, 0]), ra=float(ra[0, 0]), dec=float(dec[0, 0])))
rows.sort(key=lambda r: (r['sector'], r['when']))
for r in rows:
    if r['frac_on'] > 0 or (-200 < r['x_best'] < 2250 and -200 < r['y_best'] < 2250):
        print(r['sector'], f"{r['cam']}-{r['ccd']}", r['when'], round(r['btjd'], 1), 'on', round(r['frac_on'], 2), 'xy', round(r['x_best'], 1), round(r['y_best'], 1), 'x99', [round(v) for v in r['x_p']], 'y99', [round(v) for v in r['y_p']], 'delta', round(r['delta'], 2), 'r', round(r['r'], 2))
json.dump(rows, open('predict_sectors.json', 'w'), indent=1)
# sky positions at a few dates for later use
