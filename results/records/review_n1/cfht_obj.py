"""Reviewer, step 1b. The source at the claimed places: per-frame position, flux, width; forced photometry at the same
sky place on the other night; in-night motion. cfht_obj.py CAT.pkl OUT.json"""
import sys, pickle, json, numpy as np, sep
sys.path.insert(0, '.'); from cfht_cat import aper
P = pickle.load(open(sys.argv[1], 'rb'))
MAIN = __name__ == '__main__'
RA0, DE0 = 28.9694, 16.7407
def tan(ra, de):
    ra, de = np.radians(ra), np.radians(de); a0, d0 = np.radians(RA0), np.radians(DE0)
    c = np.sin(d0) * np.sin(de) + np.cos(d0) * np.cos(de) * np.cos(ra - a0)
    return np.degrees(np.cos(de) * np.sin(ra - a0) / c) * 3600, np.degrees((np.cos(d0) * np.sin(de) - np.sin(d0) * np.cos(de) * np.cos(ra - a0)) / c) * 3600
def untan(xi, eta):
    x, y = np.radians(xi / 3600), np.radians(eta / 3600); a0, d0 = np.radians(RA0), np.radians(DE0)
    r = np.hypot(x, y); c = np.arctan(r)
    de = np.arcsin(np.cos(c) * np.sin(d0) + y * np.sin(c) * np.cos(d0) / r); ra = a0 + np.arctan2(x * np.sin(c), r * np.cos(d0) * np.cos(c) - y * np.sin(d0) * np.sin(c))
    return float(np.degrees(ra)), float(np.degrees(de))
# claimed places (results/followup/n1_rules.txt, C2 result) and claimed rate
CL = {13: (28.98122, 16.74358, 55178 + (6 + 35 / 60 + 35 / 3600) / 24), 14: (28.95756, 16.73778, 55179 + (5 + 28 / 60) / 24)}
RATE = np.array([-85., -21.])       # arcsec/day E, N
def pix(e, sk):
    A = e['c'][1:].T; return np.linalg.solve(A, np.asarray(sk) - e['c'][0])
def forced(fr, sk):
    for e in fr['E']:
        x, y = pix(e, sk); ny, nx = e['img'].shape
        if 6 < x < nx - 6 and 6 < y < ny - 6 and not e['bad'][int(y) - 5:int(y) + 6, int(x) - 5:int(x) + 6].any():
            f, fe = aper(e['img'], e['bad'], np.array([x]), np.array([y]), fr['fw'], e['rms'], e['gain'])
            # empirical noise: same aperture at 300 random empty places on this chip
            rng = np.random.default_rng(3); xx = rng.uniform(20, nx - 20, 900); yy = rng.uniform(20, ny - 20, 900); okk = np.array([not e['bad'][int(b) - 17:int(b) + 18, int(a) - 17:int(a) + 18].any() for a, b in zip(xx, yy)]); xx, yy = xx[okk], yy[okk]; ff, _ = aper(e['img'], e['bad'], xx, yy, fr['fw'], e['rms'], e['gain'])
            emp = 1.48 * np.median(np.abs(ff - np.median(ff)))
            return e, float(f[0]), float(emp), (x, y)
    return None, np.nan, np.nan, None
def main():
    res = {}
    for band in 'rz':
        for night in (13, 14):
            ra, de, t0 = CL[night]; p0 = np.array(tan(ra, de)); rows = []
            ids = sorted(k for k, v in P.items() if v['band'] == band and int(v['mjd']) == 55165 + night)
            oth = sorted(k for k, v in P.items() if v['band'] == band and int(v['mjd']) == 55165 + (27 - night))
            for k in ids:
                fr = P[k]; pred = p0 + RATE * (fr['mjd'] - t0); best = None
                for e in fr['E']:
                    d = np.hypot(*(e['sky'] - pred).T); i = d.argmin()
                    if d[i] < 2.5 and (best is None or e['ap'][i] / e['ae'][i] > best[2]): best = (e, i, e['ap'][i] / e['ae'][i])
                e2, f, emp, xy = forced(fr, pred)
                if best is None: rows.append(dict(frame=k, mjd=fr['mjd'], found=False, forced_sn=f / emp if emp else None)); continue
                e, i, sn = best; st = e['stars']
                rows.append(dict(frame=k, chip=e['ext'], mjd=fr['mjd'], found=True, xi=float(e['sky'][i, 0]), eta=float(e['sky'][i, 1]), dE_claim=float(e['sky'][i, 0] - p0[0]), dN_claim=float(e['sky'][i, 1] - p0[1]), dE_pred=float(e['sky'][i, 0] - pred[0]), dN_pred=float(e['sky'][i, 1] - pred[1]),
                                 sn_formal=float(sn), sn_emp=float(e['ap'][i] / emp) if emp else None, mag=float(fr['zp'] - 2.5 * np.log10(e['ap'][i])), width_ratio=float(e['r50'][i] / np.median(e['r50'][st])) if len(st) else None, elong=float(e['a'][i] / e['b'][i]), flag=int(e['flag'][i]), x=float(e['px'][i, 0]), y=float(e['px'][i, 1]), ntie=e['ntie'], tie_rms=[float(v) for v in e['tie_rms']], sep_pos_err=float(fr['fw'] * 0.186 / 2.355 / sn)))
            ok = [r for r in rows if r['found']]; out = dict(frames=rows)
            if len(ok) >= 2:
                t = np.array([r['mjd'] for r in ok]); X = np.array([[r['xi'], r['eta']] for r in ok]); tm = t.mean(); A = np.c_[np.ones(len(t)), t - tm]; c, *_ = np.linalg.lstsq(A, X, rcond=None); rs = X - A @ c
                sig = np.sqrt((rs ** 2).sum(0) / max(1, len(t) - 2)); rate_err = sig / np.sqrt(((t - tm) ** 2).sum())
                out.update(mean_mjd=float(tm), mean_ra_dec=untan(*c[0]), mean_xi_eta=[float(v) for v in c[0]], off_from_claim_at_mean_time=[float(v) for v in (c[0] - (p0 + RATE * (tm - t0)))], rate_fit=[float(v) for v in c[1]], rate_err=[float(v) for v in rate_err], scatter=[float(v) for v in sig],
                           first_to_last=[float(v) for v in (X[-1] - X[0])], first_to_last_expected=[float(v) for v in RATE * (t[-1] - t[0])], mag_median=float(np.median([r['mag'] for r in ok])), sn_stack=float(np.sqrt(sum(r['sn_emp'] ** 2 for r in ok))))
                # other night, same sky place (mean place of this night): forced aperture in each frame
                fo = []
                for k in oth:
                    e2, f, emp, xy = forced(P[k], c[0]); fo.append(dict(frame=k, sn=float(f / emp) if emp else None, lim5=float(P[k]['zp'] - 2.5 * np.log10(5 * emp)) if emp else None))
                    d = min((np.hypot(*(e['sky'] - c[0]).T).min() for e in P[k]['E']), default=99); fo[-1]['nearest_detection_arcsec'] = float(d)
                v = [x['sn'] for x in fo if x['sn'] is not None]; out['other_night'] = fo; out['other_night_sn_mean_of_frames'] = float(np.mean(v)) if v else None; out['other_night_sn_combined'] = float(np.sum(v) / np.sqrt(len(v))) if v else None
            res[f'{band}{night}'] = out
            print(f'== {band} {night} Dec 2009: found in {len(ok)} of {len(rows)} frames')
            for r in rows:
                if r['found']: print('  %s %s mjd %.5f  off claim %+.2f %+.2f  off claim+rate %+.2f %+.2f  S/N %.1f (emp %.1f)  %s %.2f  width/stars %.2f elong %.2f flag %d' % (r['frame'], r['chip'], r['mjd'], r['dE_claim'], r['dN_claim'], r['dE_pred'], r['dN_pred'], r['sn_formal'], r['sn_emp'], band, r['mag'], r['width_ratio'], r['elong'], r['flag']))
                else: print('  ', r)
            if len(ok) >= 2:
                print('  mean place RA %.5f Dec %.5f at MJD %.5f; offset from claim (moved by rate) %+.2f %+.2f arcsec' % (*out['mean_ra_dec'], out['mean_mjd'], *out['off_from_claim_at_mean_time']))
                print('  rate fit %.1f +- %.1f E, %.1f +- %.1f N arcsec/day (claimed -85, -21); first to last %+.2f %+.2f, expected %+.2f %+.2f; scatter %.3f %.3f' % (out['rate_fit'][0], out['rate_err'][0], out['rate_fit'][1], out['rate_err'][1], *out['first_to_last'], *out['first_to_last_expected'], *out['scatter']))
                print('  median mag %.2f, sum S/N %.1f; other night same place: per-frame S/N' % (out['mag_median'], out['sn_stack']), [round(x['sn'], 1) if x['sn'] is not None else None for x in fo], 'combined %.1f' % out['other_night_sn_combined'], '5-sigma single-frame limit', [round(x['lim5'], 2) if x['lim5'] else None for x in fo][:2], 'nearest detection', [round(x['nearest_detection_arcsec'], 1) for x in fo])
    json.dump(res, open(sys.argv[2], 'w'), indent=1)
if MAIN: main()
