"""MPC Isolated Tracklet File (fetched 24 Dec 2026 14:27 UTC, Last-Modified 13:27 UTC, 129 MB) against two bright fast-range TESS peaks.
(1) sector dates +-30 d: all unlinked observations within 3' of the track (one-sector orbit of ../tess_orbits.json, seen from the geocentre).
(2) 2010-2026 on the one-body orbit S1+S29: strip of half-width W(t) = 2' + 1.5' per year from the nearer sector (at most 20'), across and along.
    Tracklet = same id on one night; 'fits' if its rate is within 20% and its direction within 15 deg of the orbit's motion.
    Chance: the same strip moved by +-1, +-2, +-3 deg in Dec and +-1.5 deg in RA.
No magnitude cut in the search; the magnitude is listed (asked range 19 to 21.5 is flagged)."""
import gzip, json, numpy as np, eph
from astropy.time import Time
from scipy.interpolate import CubicSpline
ORB = json.load(open('../tess_orbits.json')); J0 = {}
def jd0(y, m):
    if (y, m) not in J0: J0[(y, m)] = Time(f'{y}-{m:02d}-01T00:00:00', scale='utc').jd - 1
    return J0[(y, m)]
T = []; R = []; D = []; MG = []; ST = []; ID = []; n = 0
with gzip.open('/home/user/work-r/peak2/itf/itf.txt.gz', 'rt', encoding='latin1') as f:
    for l in f:
        try:
            y = int(l[15:19])
            if y < 2010: continue
            d_ = (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1)
            if not -75 < d_ < 0: continue
            r_ = 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600); t = jd0(y, int(l[20:22])) + float(l[23:32])
        except ValueError: continue
        n += 1; T.append(t); R.append(r_); D.append(d_); ID.append(l[5:12]); ST.append(l[77:80])
        try: MG.append(float(l[65:70]))
        except ValueError: MG.append(np.nan)
T, R, D, MG = map(np.array, (T, R, D, MG)); ID = np.array(ID); ST = np.array(ST); print('observations read (2010 on, Dec -75 to 0):', n, flush=True)
V = np.c_[np.cos(np.radians(D)) * np.cos(np.radians(R)), np.cos(np.radians(D)) * np.sin(np.radians(R)), np.sin(np.radians(D))]
def track(key, jd_a, jd_b):
    o = ORB[key]; O = eph.Orbit(o['state'], o['epoch_jd_tdb'], jd_a - 3, jd_b + 3); g = np.arange(jd_a, jd_b + .5, .5); tdb, ob = eph.observer(g, None); ra, de, _ = O.seen(tdb, ob); return g, ra, de
def near(g, ra, de, dra=0., dde=0.):
    """Offsets (east, north, arcsec) of every observation in the time range from the track (shifted by dra, dde deg), and the track rate."""
    m = (T > g[0]) & (T < g[-1]); idx = np.where(m)[0]; cr = CubicSpline(g, np.unwrap(np.radians(ra)) ); cd = CubicSpline(g, de); r0 = np.degrees(cr(T[idx])) + dra; d0 = cd(T[idx]) + dde
    E = ((R[idx] - r0 + 180) % 360 - 180) * np.cos(np.radians(d0)) * 3600; N = (D[idx] - d0) * 3600
    vE = np.degrees(cr(T[idx], 1)) * np.cos(np.radians(d0)) * 3600; vN = cd(T[idx], 1) * 3600; return idx, E, N, vE, vN
def tracklets(idx, E, N, vE, vN, sel):
    out = []
    for key in sorted({(ID[i], int(T[i] - .5)) for i in idx[sel]}, key=lambda k: k[1]):
        k = np.where(sel & (ID[idx] == key[0]) & ((T[idx] - .5).astype(int) == key[1]))[0]; k = k[np.argsort(T[idx][k])]; i = idx[k]; dt = T[i[-1]] - T[i[0]]
        r = dict(tracklet=key[0].strip(), station=str(ST[i[0]]), date=Time(T[i[0]], format='jd').iso[:16], n=len(i), mag=[None if np.isnan(x) else float(x) for x in MG[i]], offset_E=float(E[k].mean()), offset_N=float(N[k].mean()), dist_arcsec=float(np.hypot(E[k], N[k]).mean()), track_rate_E=float(vE[k].mean()), track_rate_N=float(vN[k].mean()))
        if len(i) >= 2 and dt > 0.004:
            c = np.cos(np.radians(D[i[0]])); oe = ((R[i[-1]] - R[i[0]] + 180) % 360 - 180) * c * 3600 / dt; on = (D[i[-1]] - D[i[0]]) * 3600 / dt; r['obs_rate_E'] = float(oe); r['obs_rate_N'] = float(on)
            ro = np.hypot(oe, on); rt = np.hypot(r['track_rate_E'], r['track_rate_N']); ang = np.degrees(np.arccos(np.clip((oe * r['track_rate_E'] + on * r['track_rate_N']) / max(ro * rt, 1e-9), -1, 1))); r['rate_ratio'] = float(ro / rt); r['angle_deg'] = float(ang); r['motion_fits'] = bool(abs(ro / rt - 1) < .2 and ang < 15)
        else: r['motion_fits'] = None
        out.append(r)
    return out
res = dict(file='MPC itf.txt.gz, fetched 2026-12-24 14:27 UTC, Last-Modified 13:27 UTC, 129,027,827 bytes', observations_read_2010_on_south=n)
# ---- (1) sector windows
for key, a, b in (('S1', '2018-07-25', '2018-08-22'), ('S29', '2020-08-26', '2020-09-22')):
    ja, jb = Time(a).jd - 30, Time(b).jd + 30; g, ra, de = track(key, ja, jb); idx, E, N, vE, vN = near(g, ra, de); d = np.hypot(E, N); sel = d < 180
    tl = tracklets(idx, E, N, vE, vN, sel); ctl = [int((np.hypot(*near(g, ra, de, x, y)[1:3]) < 180).sum()) for x, y in ((0, 1), (0, -1), (0, 2), (0, -2), (1.5, 0), (-1.5, 0), (0, 3), (0, -3))]
    res[f'sector_window_{key}'] = dict(window=[a, b], plus_minus_days=30, observations_within_3arcmin=int(sel.sum()), within_10arcmin=int((d < 600).sum()), within_1deg=int((d < 3600).sum()), tracklets=tl, shifted_strips_counts_within_3arcmin=ctl, track_rate_arcsec_per_day=[float(np.median(vE)), float(np.median(vN))] if len(vE) else None)
    print(f'(1) {key}: unlinked observations within 3 arcmin of the track, {a} to {b} +-30 d:', int(sel.sum()), '| within 10 arcmin', int((d < 600).sum()), '| within 1 deg', int((d < 3600).sum()), '| shifted strips', ctl, flush=True)
    for r in tl: print('    ', {k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()})
# ---- (2) one-body orbit, 2010-2026
ja, jb = Time('2010-01-01').jd, Time('2026-12-20').jd; g, ra, de = track('S1+S29', ja, jb); mid = np.array([Time('2018-08-08').jd, Time('2020-09-08').jd])
def strip(dra, dde):
    idx, E, N, vE, vN = near(g, ra, de, dra, dde); yr = np.min(abs(T[idx][:, None] - mid[None]), 1) / 365.25; Wd = np.minimum(120 + 90 * yr, 1200); sel = np.hypot(E, N) < Wd; return idx, E, N, vE, vN, sel
idx, E, N, vE, vN, sel = strip(0, 0); tl = tracklets(idx, E, N, vE, vN, sel); hits = [r for r in tl if r['motion_fits']]; ctl = []
for x, y in ((0, 1), (0, -1), (0, 2), (0, -2), (0, 3), (0, -3), (1.5, 0), (-1.5, 0)):
    i2, E2, N2, v1, v2, s2 = strip(x, y); t2 = tracklets(i2, E2, N2, v1, v2, s2); ctl.append(dict(shift=[x, y], observations=int(s2.sum()), tracklets=len(t2), motion_fits=sum(1 for r in t2 if r['motion_fits'])))
res['one_body_orbit_2010_2026'] = dict(strip='half-width 2 arcmin + 1.5 arcmin per year from the nearer sector, at most 20 arcmin', observations_in_strip=int(sel.sum()), tracklets=tl, tracklets_whose_motion_fits=hits, shifted_strips=ctl, expected_by_chance=dict(observations=float(np.mean([c['observations'] for c in ctl])), tracklets=float(np.mean([c['tracklets'] for c in ctl])), motion_fits=float(np.mean([c['motion_fits'] for c in ctl]))))
print('(2) one-body orbit 2010-2026: observations in the strip', int(sel.sum()), 'tracklets', len(tl), 'with fitting motion', len(hits), '| shifted strips:', [(c['observations'], c['tracklets'], c['motion_fits']) for c in ctl])
for r in tl: print('    ', {k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()})
json.dump(res, open('itf_scan.json', 'w'), indent=1)
