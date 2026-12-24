"""Blind search of one DECam exposure for an uncatalogued star-like source inside the predicted region (extension rule in rules.txt).
Usage: ext_search.py NAME EXPNUM LAYER BAND_LO BAND_HI CHIP [CHIP ...]   (region from the orbit file given by env ORB, default ext_predictions.json)"""
import sys, os, re, json, gzip, numpy as np, sep, requests, warnings
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import orbit, fetch, measure as MM
OUT = '/home/user/work-r/bright2/out/'; G2D = json.load(open(HERE + 'gaia_to_decam.json'))
def load_orbit():
    o = json.load(open(HERE + os.environ.get('ORB', 'ext_predictions.json')))['orbit']; return np.array(o['state']), o['epoch_jd_tdb'], np.array(o['cov'])
def sky(utc_jd, x, t0, C):
    w, V = np.linalg.eigh(C); S = V * np.sqrt(np.clip(w, 0, None)); a, d, r = orbit.predict(utc_jd, x0=x, t0=t0); c = np.cos(np.radians(d[0])); Jm = np.zeros((2, 6))
    for i in range(6):
        a2, d2, _ = orbit.predict(utc_jd, x0=x + S[:, i], t0=t0); a1, d1, _ = orbit.predict(utc_jd, x0=x - S[:, i], t0=t0); Jm[:, i] = [(a2[0] - a1[0]) * c * 3600 / 2, (d2[0] - d1[0]) * 3600 / 2]
    a3, d3, _ = orbit.predict(utc_jd + 1 / 24, x0=x, t0=t0)
    return a[0], d[0], r[0], Jm @ Jm.T, [(a3[0] - a[0]) * c * 3600, (d3[0] - d[0]) * 3600]
def listing(ra, de):
    rows = []
    for layer in ('ls-dr10', 'ls-dr11'):
        try: t = fetch.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=layer), tries=2).text
        except Exception: continue
        rows += [r + (layer,) for r in re.findall(r'/viewer/ccd/' + layer + r'/decam-(\d+)-(\w+)\.xhtml[^>]*>decam (\w+) [^<]*</a>,\s*([\d.]+) sec.*?(c4d_\d{6}_\d{6})', t, re.S)]
    return rows
def forced(expnum, ccd, layer, ra, de):
    f = fetch.ccd_file(expnum, ccd, layer); h = fits.open(f); P = h[0].header; E = h[-1].header; d = h[-1].data.astype(float); w = WCS(E)
    x, y = map(float, w.all_world2pix(ra, de, 0)); sig = float(E.get('FWHM', 4.5)) / 2.355; hb = 40; xi, yi = int(round(x)), int(round(y))
    if yi - hb < 0 or xi - hb < 0 or yi + hb + 1 > d.shape[0] or xi + hb + 1 > d.shape[1]: return None
    s = d[yi - hb:yi + hb + 1, xi - hb:xi + hb + 1]; s = s - np.nanmedian(s); s = np.where(np.isfinite(s), s, 0); yy, xx = np.mgrid[yi - hb:yi + hb + 1, xi - hb:xi + hb + 1]; rr = np.hypot(xx - x, yy - y)
    rms = 1.48 * np.median(abs(s)); Pm = np.exp(-rr ** 2 / (2 * sig * sig)); m = rr < 3.5 * sig; bkg = np.median(s[(rr > 5 * sig) & (rr < 9 * sig)]); amp = (Pm[m] * (s[m] - bkg)).sum() / (Pm[m] ** 2).sum()
    return dict(expnum=int(expnum), ccd=ccd, filter=P['FILTER'][:1], date_obs=P['DATE-OBS'], exptime=float(P['EXPTIME']), forced_sn=float(amp * np.sqrt((Pm[m] ** 2).sum()) / rms))
def search(name, expnum, layer, lo, hi, chips, grow=20.0, nsig=3.0, minrad=0.0):
    x, t0, C = load_orbit(); res = dict(name=name, expnum=expnum, chips=[], candidates=[], bright_rejected=[])
    for ccd in chips:
        h = fits.open(fetch.ccd_file(expnum, ccd, layer)); P = h[0].header; E = h[-1].header; raw = h[-1].data.astype(np.float32); ny, nx = raw.shape; w = WCS(E); filt = P['FILTER'][:1]
        tm = Time(P['OPENSHUT'], scale='utc') + float(P['EXPTIME']) / 2 / 86400; pra, pde, dist, Pc, rate = sky(tm.jd, x, t0, C); ww, VV = np.linalg.eigh(Pc); maj = VV[:, 1]; mnr = VV[:, 0]
        A = max(nsig * np.sqrt(ww[1]) + grow, minrad); B = max(nsig * np.sqrt(ww[0]) + grow, minrad)
        import pair_search as PS
        dq = fits.open(PS.dq_file(expnum, ccd, layer))[-1].data
        bad = ~np.isfinite(raw); data = np.where(bad, np.nanmedian(raw), raw); bk = sep.Background(data, bw=128, bh=128); sub = data - bk.back(); rms = float(bk.globalrms); sky_ = float(np.median(bk.back())); gain = float(np.clip(sky_ / rms ** 2, 0.5, 10))
        o = sep.extract(sub, 5.0, err=rms, minarea=5); fw = float(E.get('FWHM', 4.5)); flux, ferr, fl = sep.sum_circle(sub, o['x'], o['y'], 1.2 * fw, err=rms, gain=gain)
        ra, de = w.all_pix2world(o['x'], o['y'], 0); c = np.cos(np.radians(pde)); dE = (ra - pra) * c * 3600; dN = (de - pde) * 3600; al = dE * maj[0] + dN * maj[1]; ac = dE * mnr[0] + dN * mnr[1]
        inreg = (al / A) ** 2 + (ac / B) ** 2 <= 1
        g = fetch.gaia(*map(float, w.all_pix2world(nx / 2, ny / 2, 0)), 0.19, f'{expnum}_{ccd}'); ok = np.isfinite(g['pmra']); dt = (tm.jd - 2457389.0) / 365.25
        gra = np.where(ok, g['ra'] + np.nan_to_num(g['pmra']) * dt / 3.6e6 / np.cos(np.radians(g['dec'])), g['ra']); gde = np.where(ok, g['dec'] + np.nan_to_num(g['pmdec']) * dt / 3.6e6, g['dec'])
        # zero point from Gaia stars (G + polynomial in BP-RP fitted on Legacy Surveys fields measured earlier today)
        zps = []; sizes = []; size = 2 * np.sqrt(np.log(2) * (o['a'] ** 2 + o['b'] ** 2))
        for k in range(len(g)):
            if not (17.3 < g['phot_g_mean_mag'][k] < 20.0 and 0.5 < g['bp_rp'][k] < 2.5): continue
            d = np.hypot((ra - gra[k]) * c, de - gde[k]) * 3600; q = d.argmin()
            if d[q] < 0.7 and flux[q] > 0 and o['peak'][q] + sky_ < 30000: zps.append(g['phot_g_mean_mag'][k] + np.polyval(G2D[filt]['poly'], g['bp_rp'][k]) + 2.5 * np.log10(flux[q])); sizes.append(size[q])
        zp = float(np.median(zps)); zsd = float(1.48 * np.median(abs(np.array(zps) - zp))); ssz = float(np.median(sizes)); mag = zp - 2.5 * np.log10(np.clip(flux, 1e-3, None)); sn = flux / ferr
        # coverage of the region by this chip
        n = 0; m_ = 0
        for uu in np.linspace(-1, 1, 61):
            for vv in np.linspace(-1, 1, 31):
                if uu * uu + vv * vv > 1: continue
                e_ = uu * A * maj[0] + vv * B * mnr[0]; n_ = uu * A * maj[1] + vv * B * mnr[1]; xx, yy = w.all_world2pix(pra + e_ / 3600 / c, pde + n_ / 3600, 0); n += 1; m_ += (8 < xx < nx - 8) and (8 < yy < ny - 8)
        lim = float(zp - 2.5 * np.log10(20 * rms * np.sqrt(np.pi) * 1.2 * fw))
        res['chips'].append(dict(ccd=ccd, mid_utc=tm.isot, filter=filt, pred=[pra, pde], rate_arcsec_per_hour=rate, half_axes=[A, B], pa_major=float(np.degrees(np.arctan2(maj[0], maj[1])) % 180), region_share_on_chip=m_ / n, zp=zp, zp_scatter=zsd, n_zp=len(zps),
                                 fwhm_px=fw, n_sources_in_region=int(inreg.sum()), mag_at_sn20=lim, date_obs=P['DATE-OBS'], openshut=P['OPENSHUT'], exptime=float(P['EXPTIME'])))
        for q in np.where(inreg & (sn >= 20) & (mag > lo) & (mag < hi))[0]:
            dg = np.hypot((gra - ra[q]) * c, gde - de[q]) * 3600; srow = dict(ccd=ccd, x=float(o['x'][q]), y=float(o['y'][q]), ra=float(ra[q]), dec=float(de[q]), mag=float(mag[q]), sn=float(sn[q]), size_ratio=float(size[q] / ssz), along=float(al[q]), across=float(ac[q]), offset_EN=[float(dE[q]), float(dN[q])], gaia_sep=float(dg.min()))
            xq, yq = int(round(o['x'][q])), int(round(o['y'][q])); srow['dq_max_5x5'] = int(dq[max(0, yq - 2):yq + 3, max(0, xq - 2):xq + 3].max()); srow['elong'] = float(o['a'][q] / max(o['b'][q], 1e-3))
            if srow['dq_max_5x5'] != 0: srow['why'] = 'flagged in the data-quality mask (cosmic ray or bad pixel)'; res['bright_rejected'].append(srow); continue
            if dg.min() < 1.5: srow['why'] = 'Gaia source within 1.5 arcsec'; res['bright_rejected'].append(srow); continue
            ffw = MM.gfit(sub, bad, o['x'][q], o['y'][q], fw / 2.355, rms, gain, half=int(np.ceil(4 * fw / 2.355)), free_sig=True, lock=3.0)
            srow['size_ratio_moments'] = srow['size_ratio']; srow['size_ratio'] = float(ffw['sig'] / (fw / 2.355)) if ffw else 0.0     # width of a free Gaussian fit over the header seeing width
            ffx = MM.gfit(sub, bad, o['x'][q], o['y'][q], fw / 2.355, rms, gain, lock=3.0); srow['psf_chi2r'] = float(ffx['chi2r']) if ffx else 99.0
            if srow['elong'] > 1.6 or srow['psf_chi2r'] > 4.0: srow['why'] = 'not star-like (elongation %.1f, PSF-fit chi2 %.1f): cosmic-ray track or galaxy' % (srow['elong'], srow['psf_chi2r']); res['bright_rejected'].append(srow); continue
            if not (0.7 <= srow['size_ratio'] <= 1.5): srow['why'] = 'not star-like (size ratio %.2f)' % srow['size_ratio']; res['bright_rejected'].append(srow); continue
            # another night
            L = listing(ra[q], de[q]); night = name[4:10]; fo = []
            for r in sorted(set(L), key=lambda r: (-(r[2] in 'riz'), -float(r[3]))):
                if abs(int(r[4][4:10]) - int(night)) <= 1: continue
                try: f_ = forced(r[0], r[1], r[5], ra[q], de[q])
                except Exception as e: continue
                if f_: fo.append(f_)
                if len(fo) >= 2: break
            srow['other_nights'] = fo
            if not fo: srow['why'] = 'no usable image of another night'; res['bright_rejected'].append(srow); continue
            if max(f_['forced_sn'] for f_ in fo) >= 3.5: srow['why'] = 'present on another night (forced S/N %.1f)' % max(f_['forced_sn'] for f_ in fo); res['bright_rejected'].append(srow); continue
            res['candidates'].append(srow)
    return res
if __name__ == '__main__':
    name, expnum, layer, lo, hi = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), float(sys.argv[5]); kw = {}
    if os.environ.get('GROW'): kw['grow'] = float(os.environ['GROW'])
    if os.environ.get('MINRAD'): kw['minrad'] = float(os.environ['MINRAD'])
    r = search(name, expnum, layer, lo, hi, sys.argv[6:], **kw); json.dump(r, open(OUT + f'search_{name}{os.environ.get("TAG", "")}.json', 'w'), indent=1)
    for c in r['chips']: print('chip', c['ccd'], c['filter'], c['mid_utc'], 'pred %.5f %+.5f' % tuple(c['pred']), 'half axes %.0f x %.0f arcsec PA %.0f' % (*c['half_axes'], c['pa_major']), 'share on chip %.2f' % c['region_share_on_chip'], 'zp %.2f +- %.2f (%d stars)' % (c['zp'], c['zp_scatter'], c['n_zp']), 'S/N 20 at mag %.1f' % c['mag_at_sn20'], 'sources in region', c['n_sources_in_region'])
    for s in r['bright_rejected']: print('  rejected: mag %.2f S/N %.0f size %.2f at along %+.0f across %+.0f: %s' % (s['mag'], s['sn'], s['size_ratio'], s['along'], s['across'], s['why']))
    for s in r['candidates']: print('  CANDIDATE: chip %s mag %.2f S/N %.0f size %.2f  RA %.6f Dec %+.6f  offset E %+.1f N %+.1f (along %+.1f across %+.1f)  other nights %s' % (s['ccd'], s['mag'], s['sn'], s['size_ratio'], s['ra'], s['dec'], *s['offset_EN'], s['along'], s['across'], [(f['filter'], f['date_obs'][:10], round(f['forced_sn'], 1)) for f in s['other_nights']]))
