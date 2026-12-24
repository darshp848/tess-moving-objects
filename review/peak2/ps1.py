"""Pan-STARRS1 single-epoch images (warps) at predicted places: download, subtract the stack, matched filter, stack along a track.

  ps1.py get peak4            warps from ps1_list.json at the places of orbit_ztf_all.json
  ps1.py get known DES        the same for a known object (JPL Horizons places at F51), list made here
  ps1.py stack peak4|known

Full skycell files are fetched (the cutout service answered 'FITS file not found' on 24 Dec 2026), a 240" region is kept.
"""
import json, os, sys, time, io, numpy as np, requests, eph
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.coordinates import EarthLocation
import astropy.units as u
from scipy.signal import fftconvolve
from scipy.ndimage import binary_dilation, maximum_filter, map_coordinates
W = '/home/user/work-r/peak2/'; P = W + 'ps1/'; os.makedirs(P, exist_ok=True)
HALEAKALA = EarthLocation.from_geodetic(-156.2571 * u.deg, 20.7075 * u.deg, 3048 * u.m)
COL = dict(g=.60, r=0., i=-.28, z=-.40)          # band minus r
HALF = 480                                       # pixels of 0.25"
S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'
URL = 'https://ps1images.stsci.edu'


def fetch(path, fn):
    if os.path.exists(fn) and os.path.getsize(fn) > 1e5: return True
    for k in range(5):
        try:
            r = S.get(URL + path, timeout=(10, 180))
            if r.status_code == 200 and r.content[:6] == b'SIMPLE' and len(r.content) == int(r.headers.get('Content-Length', len(r.content))): open(fn + '.part', 'wb').write(r.content); os.replace(fn + '.part', fn); return True
            if r.status_code == 404: return False
        except requests.RequestException: pass
        time.sleep(3 + 3 * k)
    return False


def lin(h, d):
    """Pixel values to linear flux (PS1 images may be stored with an asinh scale)."""
    if 'BSOFTEN' in h: a = 1.0857362; return h['BOFFSET'] + h['BSOFTEN'] * 2 * np.sinh(d / a)
    return d


def horizons(des, mjd):
    out = []
    for k in range(0, len(mjd), 40):
        q = dict(format='text', COMMAND=f"'{des};'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'F51'", TLIST="'" + ' '.join('%.6f' % (m + 2400000.5) for m in mjd[k:k + 40]) + "'", QUANTITIES="'1,9'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'")
        for i in range(5):
            try:
                t = S.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, timeout=(10, 90)).text
                if '$$SOE' in t: break
            except requests.RequestException: pass
            time.sleep(3)
        for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n'): c = l.split(','); out.append((float(c[3]), float(c[4]), float(c[5])))
    return np.array(out)


def list_known(des):
    fn = W + f'ps1_list_known.json'
    if os.path.exists(fn): return json.load(open(fn))
    D = np.arange(55000., 57100., 4.); e = horizons(des, D); out = {}
    def one(i):
        for k in range(5):
            try:
                r = S.get(URL + '/cgi-bin/ps1filenames.py', params=dict(ra=f'{e[i, 0]:.5f}', dec=f'{e[i, 1]:.5f}', type='warp'), timeout=(10, 60))
                if r.ok and r.text.startswith('projcell'): return i, [l.split() for l in r.text.strip().split('\n')[1:]]
            except requests.RequestException: pass
            time.sleep(3)
        return i, []
    with ThreadPoolExecutor(4) as ex:
        for i, L in ex.map(one, range(len(D))):
            if i % 50 == 0: print(time.strftime('%H:%M:%S'), 'listing', i, len(D), len(out), flush=True)
            for l in L:
                if abs(float(l[5]) - D[i]) <= 2.01: out[l[8]] = dict(projcell=int(l[0]), subcell=int(l[1]), filt=l[4], mjd=float(l[5]), type=l[6], file=l[7])
    out = sorted(out.values(), key=lambda x: x['mjd']); json.dump(out, open(fn, 'w')); return out


def places(target, L, des=None):
    """Predicted RA, Dec at the warp mid-times (exposure about 40 s: +20 s; refined from the header later is not needed at 3"/h)."""
    mjd = np.array([x['mjd'] for x in L]) + 20 / 86400
    if target == 'known': e = horizons(des, mjd); return e[:, 0], e[:, 1], e[:, 2]
    J = json.load(open('orbit_ztf_all.json')); jd = mjd + 2400000.5; tdb, ob = eph.observer(jd, HALEAKALA); O = eph.Orbit(J.get('state', J.get('barycentric_icrf_state_au_auday')), J['epoch_jd_tdb'], tdb.min() - 5, tdb.max() + 5); ra, de, _ = O.seen(tdb, ob); return ra, de, np.full(len(L), np.nan)


def process(x, ra, de, tag):
    """One warp: region around the place, stack-subtracted, matched-filtered. Saves psi/phi and a simple TAN description."""
    out = P + f"{tag}_{x['file'].split('/')[-1]}.npz"
    if os.path.exists(out): return 'have'
    d = P + 'raw/'; os.makedirs(d, exist_ok=True); wf = d + x['file'].split('/')[-1]; mf = wf.replace('.fits', '.mask.fits'); sp = x['file'].split('.wrp.')[0] + f".stk.{x['filt']}.unconv.fits"; sf = d + sp.split('/')[-1]
    if not (fetch(x['file'], wf) and fetch(x['file'].replace('.fits', '.mask.fits'), mf) and fetch(sp, sf)): np.savez(out, fail='download'); return 'download'
    try:
        hw = fits.open(wf, memmap=False)[1]; h = hw.header; hm = fits.open(mf, memmap=False)[1]; hs = fits.open(sf, memmap=False)[1]
        # skycell TAN: x = CRPIX - (ra-CRVAL)cos... use exact gnomonic projection
        a0, d0 = np.radians(h['CRVAL1']), np.radians(h['CRVAL2']); a, dd = np.radians(ra), np.radians(de); cosc = np.sin(d0) * np.sin(dd) + np.cos(d0) * np.cos(dd) * np.cos(a - a0)
        xi = np.cos(dd) * np.sin(a - a0) / cosc; eta = (np.cos(d0) * np.sin(dd) - np.sin(d0) * np.cos(dd) * np.cos(a - a0)) / cosc
        px = h['CRPIX1'] - 1 + np.degrees(xi) / (h['CDELT1'] * h.get('PC001001', -1.)); py = h['CRPIX2'] - 1 + np.degrees(eta) / (h['CDELT2'] * h.get('PC002002', 1.))
        ix, iy = int(round(px)), int(round(py)); x0, x1, y0, y1 = max(0, ix - HALF), min(h['NAXIS1'], ix + HALF), max(0, iy - HALF), min(h['NAXIS2'], iy + HALF)
        if x1 - x0 < 200 or y1 - y0 < 200: np.savez(out, fail='edge'); return 'edge'
        Wd = lin(h, hw.section[y0:y1, x0:x1].astype('f8')); Md = hm.section[y0:y1, x0:x1]; Sd = lin(hs.header, hs.section[y0:y1, x0:x1].astype('f8'))
    except Exception as e:
        np.savez(out, fail='read:' + str(e)[:60]); return 'read'
    fin = np.isfinite(Wd) & np.isfinite(Sd) & (Md == 0)
    if fin.mean() < .3: np.savez(out, fail='blank'); return 'blank'
    bw, bs = np.median(Wd[fin]), np.median(Sd[fin]); sw = 1.4826 * np.median(abs(Wd[fin] - bw)); ss = 1.4826 * np.median(abs(Sd[fin] - bs))
    br = fin & (Sd - bs > 30 * ss) & (Wd - bw > 10 * sw)
    if br.sum() < 30: np.savez(out, fail='no bright pixels'); return 'nobright'
    sc = np.sum((Wd[br] - bw) * (Sd[br] - bs)) / np.sum((Sd[br] - bs) ** 2)
    D = (Wd - bw) - sc * (Sd - bs); m0 = np.median(D[fin]); sd = 1.4826 * np.median(abs(D[fin] - m0))
    bad = ~fin | (sc * (Sd - bs) > 5 * sd) | (abs(D - m0) > 10 * sd); bad = binary_dilation(bad, iterations=2)
    # seeing from bright stars in the warp: second moments in 11x11 boxes
    Wc = np.where(fin, Wd - bw, 0.); pk = (Wc == maximum_filter(Wc, 15)) & (Wc > 60 * sw); ys, xs = np.where(pk); sg = []
    for yy, xx in zip(ys, xs):
        if 6 <= yy < Wc.shape[0] - 6 and 6 <= xx < Wc.shape[1] - 6 and fin[yy - 5:yy + 6, xx - 5:xx + 6].all():
            b = Wc[yy - 5:yy + 6, xx - 5:xx + 6]; g = np.mgrid[-5:6, -5:6]; f = b.sum(); cy, cx = (g[0] * b).sum() / f, (g[1] * b).sum() / f; v = (((g[0] - cy) ** 2 + (g[1] - cx) ** 2) * b).sum() / f / 2
            if v > 0: sg.append(np.sqrt(v))
    sig = float(np.clip(np.median(sg) if len(sg) >= 3 else 2.2, 1.2, 4.5))            # pixels; box-limited moments run a little small
    k = np.exp(-(np.mgrid[-12:13, -12:13] ** 2).sum(0) / 2 / sig ** 2); k /= k.sum()
    w = np.where(bad, 0., 1 / sd ** 2); Dd = np.where(bad, 0., D - m0); g_ = sc * hs.header['EXPTIME']       # warp DN per unit flux at zero point 25
    psi = g_ * fftconvolve(Dd * w, k, 'same'); phi = g_ * g_ * np.clip(fftconvolve(w, k * k, 'same'), 0, None)
    ok = phi > .5 * np.median(phi[~bad]); s = psi[ok] / np.sqrt(phi[ok]); n = 1.4826 * np.median(abs(s - np.median(s))); psi[~ok] = 0; phi[~ok] = 0
    np.savez(out, psi=(psi / n ** 2).astype('f4'), phi=(phi / n ** 2).astype('f4'), x0=x0, y0=y0, crval=[h['CRVAL1'], h['CRVAL2']], crpix=[h['CRPIX1'], h['CRPIX2']], cdelt=[h['CDELT1'] * h.get('PC001001', -1.), h['CDELT2'] * h.get('PC002002', 1.)],
             n=n, sd=sd, scale=sc, stack_exptime=hs.header['EXPTIME'], warp_exptime=h['EXPTIME'], mjd_obs=h['MJD-OBS'], sigma_px=sig, nstars=len(sg), badfrac=bad.mean(), zp=h.get('FPA.ZP', np.nan), nbright=int(br.sum()))
    os.remove(wf); os.remove(mf)
    return 'ok'


def read(z, ra, de, filt):
    a0, d0 = np.radians(z['crval']); a, dd = np.radians(np.ravel(ra)), np.radians(np.ravel(de)); cosc = np.sin(d0) * np.sin(dd) + np.cos(d0) * np.cos(dd) * np.cos(a - a0)
    xi = np.cos(dd) * np.sin(a - a0) / cosc; eta = (np.cos(d0) * np.sin(dd) - np.sin(d0) * np.cos(dd) * np.cos(a - a0)) / cosc
    x = z['crpix'][0] - 1 + np.degrees(xi) / z['cdelt'][0] - z['x0']; y = z['crpix'][1] - 1 + np.degrees(eta) / z['cdelt'][1] - z['y0']
    Pm = z['psi']; Q = z['phi']; Pm = Pm - np.median(Pm[Q > 0]); c = 10 ** (-.4 * COL[filt])
    psi = map_coordinates(Pm, [y, x], order=1, cval=0.); phi = map_coordinates(Q, [y, x], order=1, cval=0.); g = map_coordinates((Q > 0).astype('f4'), [y, x], order=1, cval=0.) > .999
    return (psi * g * c).reshape(np.shape(ra)), (phi * g * c * c).reshape(np.shape(ra))


if __name__ == '__main__':
    cmd, target = sys.argv[1:3]; des = sys.argv[3] if len(sys.argv) > 3 else None
    L = [x for x in (json.load(open(W + 'ps1_list.json')) if target == 'peak4' else list_known(des)) if x['type'] == 'warp' and x['filt'] in COL]
    ra, de, V = places(target, L, des); print(target, 'warps in g r i z:', len(L), flush=True)
    if cmd == 'get':
        c = {}; os.makedirs(P + 'raw/', exist_ok=True)
        st_ = sorted({x['file'].split('.wrp.')[0] + f".stk.{x['filt']}.unconv.fits" for x in L}); print('stacks', len(st_), flush=True)
        with ThreadPoolExecutor(2) as ex: print('stacks fetched', sum(ex.map(lambda p: fetch(p, P + 'raw/' + p.split('/')[-1]), st_)), flush=True)
        with ThreadPoolExecutor(3) as ex:
            for i, st in enumerate(ex.map(lambda i: process(L[i], ra[i], de[i], target), range(len(L)))):
                c[st] = c.get(st, 0) + 1
                if i % 10 == 0: print(time.strftime('%H:%M:%S'), i, c, flush=True)
        print('done', c); json.dump(dict(L=L, ra=ra.tolist(), de=de.tolist(), V=V.tolist()), open(W + f'ps1_places_{target}.json', 'w'))
    if cmd == 'stack':
        Pl = json.load(open(W + f'ps1_places_{target}.json')); L = Pl['L']; ra, de = np.array(Pl['ra']), np.array(Pl['de']); Zs = []; keep = []
        for i, x in enumerate(L):
            f = P + f"{target}_{x['file'].split('/')[-1]}.npz"
            if not os.path.exists(f): continue
            z = dict(np.load(f))
            if 'fail' in z or not .5 <= float(z['n']) <= 2.: continue
            Zs.append(z); keep.append(i)
        keep = np.array(keep); ra, de = ra[keep], de[keep]; L = [L[i] for i in keep]; n = len(L); filt = np.array([x['filt'] for x in L]); mjd = np.array([x['mjd'] for x in L]) + 20 / 86400
        rng = np.random.default_rng(7)
        if target == 'peak4':
            J = json.load(open('orbit_ztf_all.json')); s = np.array(J['state']); tdb, ob = eph.observer(mjd + 2400000.5, HALEAKALA)
            def sky(st):
                O = eph.Orbit(st, J['epoch_jd_tdb'], tdb.min() - 5, tdb.max() + 5); return O.seen(tdb, ob)[:2]
            if 'T' in J:
                T = np.array(J['T']); Cy = np.array(J['cov_y']); A = np.stack([np.c_[eph.off(*sky(s + T[:, k] * .2), ra, de)] / .2 for k in range(6)], 2)
                Y = np.r_[np.zeros((1, 6)), rng.normal(size=(2000, 6)) @ np.linalg.cholesky(9 * Cy).T]; OFF = np.einsum('nik,dk->nid', A, Y)
            else:                                   # one common rigid offset of at most 4 arcsec (rule T6, second case)
                q = np.arange(-4, 4.01, .5); R_ = np.array([(0., 0.)] + [(a_, b_) for a_ in q for b_ in q if 0 < np.hypot(a_, b_) <= 4]); OFF = np.broadcast_to(R_.T[None], (n, 2, len(R_))).copy()
            print('draws: rms offset per warp, arcsec: median %.1f max %.1f; largest single offset %.1f' % (np.median(OFF.std(2)), OFF.std(2).max(), abs(OFF).max()))
            RM = float(os.environ.get('RMAG', 22.9))
        else:
            OFF = np.zeros((n, 2, 1)); V = np.array(Pl['V'])[keep]; RM = float(np.median(V)) - .5
        dis = [(0., 0.)]
        while len(dis) < 241:
            o = rng.uniform(-100, 100, 2)
            if 20 <= np.hypot(*o) <= 100: dis.append(tuple(o))
        dis = np.array(dis); nd = OFF.shape[2]; a = np.zeros((len(dis), nd)); b = np.zeros((len(dis), nd)); per = []; a5 = a.copy(); b5 = b.copy(); big = []
        for i in range(n):
            E = OFF[i, 0][None, :] + dis[:, 0:1]; N = OFF[i, 1][None, :] + dis[:, 1:2]; c = np.cos(np.radians(de[i])); p, q = read(Zs[i], ra[i] + E / 3600 / c, de[i] + N / 3600, filt[i]); a += p; b += q; per.append((p[0], q[0])); s1 = p / np.sqrt(np.maximum(q, 1e-12)); g5 = abs(s1) <= 5; a5 += p * g5; b5 += q * g5; big.append(((s1[1:, 0] > 5).mean(), (s1[1:, 0] < -5).mean(), float(s1[0, 0])))
        SN = a / np.sqrt(np.maximum(b, 1e-9)); F = 10 ** (-.4 * (RM - 25)); per = np.array(per)        # n,2,draws
        used = (per[:, 1, 0] > 0); best = SN[0].argmax(); ctl = SN[1:].max(1); ctl0 = SN[1:, 0]
        res = dict(target=target, warps_listed=len(Pl['L']), warps_processed=int(n), warps_with_valid_place=int(used.sum()), by_filter={f: int((used & (filt == f)).sum()) for f in COL}, assumed_r=RM,
                   expected_sn_exact=float(F * np.sqrt(b[0, 0])), sn_exact=float(SN[0, 0]), mag_r_exact=float(25 - 2.5 * np.log10(max(a[0, 0] / max(b[0, 0], 1e-9), 1e-9))), best_sn_over_draws=float(SN[0, best]), best_draw=int(best), best_offsets_arcsec_median=[float(np.median(OFF[:, 0, best])), float(np.median(OFF[:, 1, best]))],
                   expected_sn_best=float(F * np.sqrt(b[0, best])), controls=dict(n=int(len(ctl)), best_over_draws_median=float(np.median(ctl)), p95=float(np.percentile(ctl, 95)), max=float(ctl.max()), n_ge=int((ctl >= SN[0, best]).sum()), exact_mean=float(ctl0.mean()), exact_sd=float(ctl0.std()), exact_max=float(ctl0.max()), exact_n_ge=int((ctl0 >= SN[0, 0]).sum())),
                   depth_5sigma_r_per_warp_median=float(np.median(25 - 2.5 * np.log10(5 / np.sqrt(per[used, 1, 0])))), nights=len({int(m - .4) for m in mjd[used]}), mjd_range=[float(mjd[used].min()), float(mjd[used].max())] if used.any() else None)
        S5 = a5 / np.sqrt(np.maximum(b5, 1e-9)); c5 = S5[1:].max(1); big = np.array(big)
        res['posthoc_clip5'] = dict(note='NOT in the rule written before: single-warp reads beyond +-5 sigma are left out, at the target and at the controls alike', sn_exact=float(S5[0, 0]), best_over_draws=float(S5[0].max()), controls_exact_mean=float(S5[1:, 0].mean()), controls_exact_sd=float(S5[1:, 0].std()), controls_exact_max=float(S5[1:, 0].max()), controls_best_median=float(np.median(c5)), controls_best_p95=float(np.percentile(c5, 95)), controls_best_max=float(c5.max()), n_ge_best=int((c5 >= S5[0].max()).sum()), n_ge_exact=int((S5[1:, 0] >= S5[0, 0]).sum()),
                                    share_of_control_reads_above_5=float(big[:, 0].mean()), share_below_minus_5=float(big[:, 1].mean()), single_warp_sn_at_target=[round(float(x), 2) for x in big[:, 2][per[:, 1, 0] > 0]])
        nb = {}
        for i in np.where(per[:, 1, best] > 0)[0]: k = int(mjd[i] - .4); nb.setdefault(k, [0., 0., 0]); nb[k][0] += per[i, 0, best]; nb[k][1] += per[i, 1, best]; nb[k][2] += 1
        res['per_night_at_best'] = {str(k): [round(float(v[0] / np.sqrt(v[1])), 2), v[2]] for k, v in sorted(nb.items())}
        for f in COL:
            m = (filt == f) & (per[:, 1, best] > 0)
            if m.any(): res['sn_' + f] = float(per[m, 0, best].sum() / np.sqrt(per[m, 1, best].sum()))
        print(json.dumps(res, indent=1)); json.dump(res, open(f't7_ps1_{target}.json', 'w'), indent=1)
