"""FAILED ATTEMPT, kept for the record (see README section 7): the star tie does not converge, so no result of this script is valid.
CFHT MegaPrime single images of September 2009 (and October 2008) at the peak 2 places: rule T7 in rules.txt.
Cutouts from CADC (processed 'p' files, one CCD region of 0.03 deg radius), Gaia DR3 tie (VizieR), Gaussian matched filter."""
import json, os, io, time, sys, numpy as np, requests, warnings, eph
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import EarthLocation
import astropy.units as u
from scipy.signal import fftconvolve
from scipy.ndimage import maximum_filter, map_coordinates
warnings.simplefilter('ignore')
W = '/home/user/work-r/peak2/cfht/'; os.makedirs(W, exist_ok=True); S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'
MK = EarthLocation.from_geodetic(-155.4689 * u.deg, 19.8253 * u.deg, 4204 * u.m)
J = json.load(open('orbit_theirs.json')); O = eph.Orbit(J['barycentric_icrf_state_au_auday'], J['epoch_jd_tdb'], 2454700, 2455200)
EXP = {'N1 2008-10-26': [1038341, 1038342, 1038343], 'N2 2009-09-19': [1118978, 1118979], 'N3 2009-09-20': [1119092, 1119093, 1119094, 1119102, 1119103, 1119104], 'N4 2009-09-21': [1119414, 1119451]}
def place(mjd):
    tdb, ob = eph.observer(np.array([mjd + 2400000.5]), MK); ra, de, _ = O.seen(tdb, ob); return float(ra[0]), float(de[0])
def cut(i, ra, de, tag):
    fn = W + f'{i}_{tag}.fits'
    if os.path.exists(fn): return fn if os.path.getsize(fn) > 3000 else None
    for k in range(3):
        try:
            r = S.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync', params=dict(ID=f'cadc:CFHT/{i}p.fits.fz', CIRCLE=f'{ra:.5f} {de:.5f} 0.03'), timeout=(15, 150))
            if r.status_code == 200 and r.content[:6] == b'SIMPLE': open(fn, 'wb').write(r.content); return fn
            if r.status_code in (400, 404): open(fn, 'wb').write(b''); return None
        except requests.RequestException: pass
        time.sleep(3)
    return None
def gaia(ra, de):
    """Gaia DR3 stars (epoch 2016.0) in a box of 0.3 x 0.2 deg round the rounded place. VizieR first, then the ESA archive."""
    ra, de = round(ra * 5) / 5, round(de * 5) / 5; fn = W + f'gaia_{ra:.1f}_{de:.1f}.csv'
    if not os.path.exists(fn):
        box = (ra - .22, ra + .22, de - .16, de + .16); txt = None
        for k in range(4):
            try:
                if k % 2 == 0: r = S.post('https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY='SELECT RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag FROM "I/355/gaiadr3" WHERE RA_ICRS BETWEEN %.4f AND %.4f AND DE_ICRS BETWEEN %.4f AND %.4f AND Gmag BETWEEN 15.5 AND 20.7' % box), timeout=(15, 120))
                else: r = S.post('https://gea.esac.esa.int/tap-server/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY='SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE ra BETWEEN %.4f AND %.4f AND dec BETWEEN %.4f AND %.4f AND phot_g_mean_mag BETWEEN 15.5 AND 20.7' % box), timeout=(15, 120))
                if r.status_code == 200 and r.text.count('\n') > 5: txt = r.text; print('Gaia from', 'VizieR' if k % 2 == 0 else 'ESA', r.text.count('\n') - 1, 'stars', flush=True); break
            except requests.RequestException as e: print('Gaia try', k, type(e).__name__, flush=True)
            time.sleep(3)
        if txt is None: return np.zeros((0, 5))
        open(fn, 'w').write(txt)
    a = np.genfromtxt(fn, delimiter=',', skip_header=1, filling_values=0.); return a.reshape(-1, 5)
def load(fn, mjd):
    """S/N map, WCS tied to Gaia at the epoch, noise, kernel width."""
    h = fits.open(fn)[0]; d = h.data.astype('f8'); H = h.header; w = WCS(H); sat = d > 60000; d = d - np.median(d[::4, ::4]); sd = 1.4826 * np.median(abs(d[::2, ::2])); G = gaia(*w.all_pix2world(d.shape[1] / 2, d.shape[0] / 2, 0)); yr = (mjd - 57388.5) / 365.25       # Gaia DR3 epoch 2016.0
    gra = G[:, 0] + np.nan_to_num(G[:, 2]) * yr / 3.6e6 / np.cos(np.radians(G[:, 1])); gde = G[:, 1] + np.nan_to_num(G[:, 3]) * yr / 3.6e6; x, y = w.all_world2pix(gra, gde, 0)
    inb = (x > 20) & (x < d.shape[1] - 20) & (y > 20) & (y < d.shape[0] - 20); x, y = x[inb], y[inb]
    pk = (d == maximum_filter(d, 9)) & (d > 15 * sd) & ~maximum_filter(sat, 15); py_, px_ = np.where(pk); cen = []; sg = []
    for yy, xx in zip(py_, px_):
        if not (6 < xx < d.shape[1] - 6 and 6 < yy < d.shape[0] - 6): continue
        c = np.clip(d[yy - 5:yy + 6, xx - 5:xx + 6], 0, None); g = np.mgrid[-5:6, -5:6]; f = c.sum(); my, mx = (g[0] * c).sum() / f, (g[1] * c).sum() / f; cen.append((xx + mx, yy + my)); sg.append(np.sqrt((((g[0] - my) ** 2 + (g[1] - mx) ** 2) * c).sum() / f / 2))
    cen = np.array(cen).reshape(-1, 2); off = np.zeros(2); rms = np.array([np.nan, np.nan]); nm = 0
    if len(cen) and len(x):
        DX = cen[:, None, 0] - x[None]; DY = cen[:, None, 1] - y[None]; m = (abs(DX) < 120) & (abs(DY) < 120); hh, ex, ey = np.histogram2d(DX[m], DY[m], bins=60, range=[[-120, 120], [-120, 120]]); j = np.unravel_index(hh.argmax(), hh.shape); o0 = np.array([ex[j[0]] + 2, ey[j[1]] + 2]); print('   tie: Gaia stars in cutout', len(x), 'bright peaks', len(cen), 'histogram top cell', int(hh.max()), 'second', int(np.sort(hh.ravel())[-2]), flush=True)
        for _ in range(3):
            m2 = np.hypot(DX - o0[0], DY - o0[1]) < 3
            if m2.sum() >= 3: o0 = np.array([np.median(DX[m2]), np.median(DY[m2])])
        m2 = np.hypot(DX - o0[0], DY - o0[1]) < 2; nm = int(m2.sum())
        if nm >= 3: off = o0; rms = np.array([1.4826 * np.median(abs(DX[m2] - o0[0])), 1.4826 * np.median(abs(DY[m2] - o0[1]))])
    dx = np.zeros((nm, 2)); sig = float(np.clip(np.median(sg) if len(sg) >= 4 else 1.8, 1.2, 4.))
    k = np.exp(-(np.mgrid[-10:11, -10:11] ** 2).sum(0) / 2 / sig ** 2); k /= k.sum(); good = ~sat; psi = fftconvolve(np.where(good, d, 0), k, 'same') / sd ** 2; phi = fftconvolve(good.astype(float), k * k, 'same') / sd ** 2
    sn = psi / np.sqrt(np.maximum(phi, 1e-12)); sn = (sn - np.median(sn)) / (1.4826 * np.median(abs(sn - np.median(sn)))); flux = psi / np.maximum(phi, 1e-12)
    return dict(sn=sn, flux=flux, w=w, off=off, nstar=len(dx), rms=rms * .187, sig=sig * .187 * 2.355, H=H, shape=d.shape)
def pix(L, ra, de):
    x, y = L['w'].all_world2pix(ra, de, 0); return x + L['off'][0], y + L['off'][1]
def sky(L, x, y):
    return L['w'].all_pix2world(x - L['off'][0], y - L['off'][1], 0)
def peak(L, ra, de, rad=3.0):
    """Highest S/N within rad arcsec of (ra, de): value, offset E, N (arcsec), sky place; and S/N exactly at the place."""
    x, y = pix(L, ra, de); ix, iy = int(round(float(x))), int(round(float(y))); r = int(rad / .187) + 1; s = L['sn']
    if not (r + 2 < ix < s.shape[1] - r - 2 and r + 2 < iy < s.shape[0] - r - 2): return None
    g = np.mgrid[-r:r + 1, -r:r + 1]; m = np.hypot(g[0] + iy - y, g[1] + ix - x) * .187 <= rad; b = np.where(m, s[iy - r:iy + r + 1, ix - r:ix + r + 1], -99); j = np.unravel_index(b.argmax(), b.shape); py, px = iy - r + j[0], ix - r + j[1]
    a, d_ = sky(L, px, py); return dict(sn=float(b[j]), E=float((a - ra) * np.cos(np.radians(de)) * 3600), N=float((d_ - de) * 3600), ra=float(a), dec=float(d_), at_place=float(s[iy, ix]), flux=float(L['flux'][py, px]))
if __name__ == '__main__':
    info = {}; res = {}
    for night, ids in EXP.items():
        for i in ids:
            # header time first: a small cutout at a rough place (time from the CADC list is good to seconds)
            pass
    H = {h['obs']: h for h in json.load(open('cadc_search.json'))['hits'] if h['instrument'] == 'MegaPrime'}
    P = {}
    for night, ids in EXP.items():
        for i in ids: m = H[str(i)]['mjd'] + float(H[str(i)]['exptime']) / 2 / 86400; P[i] = (m, *place(m), H[str(i)]['band'][0])
    night_of = {i: n for n, ids in EXP.items() for i in ids}
    # own-place cutouts
    Ld = {}
    for i, (m, ra, de, b) in P.items():
        fn = cut(i, ra, de, 'own')
        try: Ld[i] = load(fn, m) if fn else None
        except Exception as e: Ld[i] = None; print(i, 'unreadable', str(e)[:60])
        if Ld[i] is None: print(i, night_of[i], b, 'place not on a chip or no cutout', flush=True); continue
        L = Ld[i]; p = peak(L, ra, de); zp = L['H'].get('PHOT_C'); ex = L['H'].get('EXPTIME')
        mag = (zp - 2.5 * np.log10(max(p['flux'], 1e-9) / ex)) if p and zp else None
        # controls: 150 displaced places, 20" to 60"
        rng = np.random.default_rng(i); cs = []
        while len(cs) < 150:
            o = rng.uniform(-60, 60, 2)
            if 20 <= np.hypot(*o) <= 60:
                q = peak(L, ra + o[0] / 3600 / np.cos(np.radians(de)), de + o[1] / 3600)
                if q: cs.append((q['sn'], q['at_place'], q['E'] , q['N'], o[0], o[1]))
        cs = np.array(cs); res[i] = dict(night=night_of[i], band=b, mjd_mid=m, pred_ra=ra, pred_dec=de, gaia_stars=L['nstar'], wcs_shift_px=L['off'].tolist(), tie_rms_arcsec=L['rms'].tolist(), fwhm=L['sig'], peak=p, mag=mag, controls_with_peak_ge5=float((cs[:, 0] >= 5).mean()), controls_median_peak=float(np.median(cs[:, 0])), ctl=cs.tolist())
        print(i, night_of[i], b, 'MJD %.4f' % m, 'pred %.5f %+.5f' % (ra, de), 'Gaia stars', L['nstar'], 'shift px', L['off'].round(1), 'tie rms"', L['rms'].round(2), 'FWHM %.2f"' % L['sig'], '| peak in 3": S/N %.1f at E %+.2f N %+.2f, at exact place %.1f, mag %s | controls: %.0f%% have a peak >= 5, median peak %.1f' % (p['sn'], p['E'], p['N'], p['at_place'], None if mag is None else round(mag, 2), 100 * (cs[:, 0] >= 5).mean(), np.median(cs[:, 0])), flush=True)
    # sum in the object's frame: a moving source adds up, a fixed one smears (the place moves 5"/h)
    g_ = np.arange(-8, 8.01, .2); GE, GN = np.meshgrid(g_, g_); RR = np.hypot(GE, GN); stk = {}
    def summed(ids, dE=0., dN=0.):
        a_ = np.zeros(GE.shape); n_ = 0
        for i in ids:
            L = Ld.get(i)
            if L is None: continue
            m, ra, de, b = P[i]; x, y = pix(L, ra + (GE + dE) / 3600 / np.cos(np.radians(de)), de + (GN + dN) / 3600); v = map_coordinates(L['sn'], [y, x], order=1, cval=np.nan)
            if np.isfinite(v).all(): a_ += v; n_ += 1
        return (a_ / np.sqrt(max(n_, 1))), n_
    rng = np.random.default_rng(1)
    for lab, ids in (('N3 g', EXP['N3 2009-09-20'][:3]), ('N3 i', EXP['N3 2009-09-20'][3:]), ('N3 g+i', EXP['N3 2009-09-20']), ('N2 g', EXP['N2 2009-09-19']), ('N1 i', EXP['N1 2008-10-26'])):
        M, n_ = summed(ids)
        if n_ == 0: continue
        k = RR <= 3; j = np.unravel_index(np.where(k, M, -99).argmax(), M.shape); cs = []
        while len(cs) < 150:
            o = rng.uniform(-60, 60, 2)
            if 20 <= np.hypot(*o) <= 60:
                Mc, nc = summed(ids, o[0], o[1])
                if nc == n_: cs.append(float(np.where(k, Mc, -99).max()))
        cs = np.array(cs); stk[lab] = dict(images=n_, sum_at_place=float(M[40, 40]), best_in_3=float(M[j]), E=float(GE[j]), N=float(GN[j]), controls_median=float(np.median(cs)), controls_p99=float(np.percentile(cs, 99)), controls_max=float(cs.max()), n_ge=int((cs >= M[j]).sum()))
        print('SUM in the object frame', lab, {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in stk[lab].items()}, flush=True)
    json.dump(stk, open('t7_cfht_sum.json', 'w'), indent=1)
    # same sky on another night: the peak's sky place of image i, read in the images of other nights (cutout centred there)
    for i, r in res.items():
        if r['peak'] is None: continue
        r['other_nights'] = []
        for j, (m, ra, de, b) in P.items():
            if night_of[j] == night_of[i] or night_of[i][:2] == 'N1' or night_of[j][:2] == 'N1': continue
            fn = cut(j, r['peak']['ra'], r['peak']['dec'], f'at{i}')
            if not fn: continue
            L = load(fn, m); q = peak(L, r['peak']['ra'], r['peak']['dec'], rad=0.8)
            if q: r['other_nights'].append(dict(image=j, night=night_of[j], band=b, sn_within_0p8=q['sn'], at_place=q['at_place']))
        print(i, r['night'], r['band'], 'same sky on other nights:', [(o['image'], o['band'], round(o['sn_within_0p8'], 1)) for o in r['other_nights']], flush=True)
    for r in res.values(): r.pop('ctl', None)
    json.dump(res, open('t7_cfht.json', 'w'), indent=1)
