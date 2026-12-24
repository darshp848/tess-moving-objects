"""Blind mover search in exposures of one night along the strip of the one-body TESS orbit (rules.txt, extension E3 widened):
sources that are in no Gaia entry, not flagged in the data-quality mask, not at the same sky place in the other exposure, and that
pair up across two exposures with the displacement the orbit predicts (rate x time difference).
Usage: pair_search.py nameA nameB [nameC ...]   (env ORB = orbit file, default ext_predictions.json)"""
import sys, os, re, json, gzip, itertools, numpy as np, sep, warnings
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import ext_search as ES, fetch
from concurrent.futures import ThreadPoolExecutor
def dq_file(expnum, ccd, layer):
    f = fetch.D + f'dq-{expnum}-{ccd}.fits'
    if not os.path.exists(f):
        b = fetch.get(f'https://www.legacysurvey.org/viewer/dq-data/{layer}/decam-{expnum}-{ccd}').content; open(f, 'wb').write(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
    return f
def chips_for(name, x, t0, C, nsig=3.0):
    d, t = name.split('_')[1:3]; mjd = Time(f'20{d[:2]}-{d[2:4]}-{d[4:6]}T{t[:2]}:{t[2:4]}:{t[4:6]}', scale='utc').mjd + 45 / 86400
    pra, pde, dist, P, rate = ES.sky(mjd + 2400000.5, x, t0, C); w, V = np.linalg.eigh(P); maj = V[:, 1]; c = np.cos(np.radians(pde)); L = nsig * np.sqrt(w[1]) + 60; found = {}
    def one(s):
        ra = pra + s * maj[0] / 3600 / c; de = pde + s * maj[1] / 3600; out = []
        for layer in ('ls-dr10',):
            for cut in ({}, {'cut': ''}):
                try: txt = fetch.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=layer, **cut), tries=2).text
                except Exception: continue
                for r in re.findall(r'/viewer/ccd/' + layer + r'/decam-(\d+)-(\w+)\.xhtml[^>]*>decam (\w+) [^<]*</a>,\s*([\d.]+) sec.*?(c4d_\d{6}_\d{6})', txt, re.S):
                    if r[4] == name: out.append((int(r[0]), r[1], layer))
        return out
    with ThreadPoolExecutor(6) as ex:
        for o in ex.map(one, np.arange(-L, L + 1, 240.0)):
            for k in o: found[k[:2]] = k
    return list(found.values()), L
def sources(name, chips, x, t0, C, L):
    S = []
    for expnum, ccd, layer in chips:
        try: h = fits.open(fetch.ccd_file(expnum, ccd, layer)); dq = fits.open(dq_file(expnum, ccd, layer))[-1].data
        except Exception as e: print('   chip not served:', name, ccd, str(e)[:80]); continue
        P = h[0].header; E = h[-1].header; raw = h[-1].data.astype(np.float32); w = WCS(E); tm = Time(P['OPENSHUT'], scale='utc') + float(P['EXPTIME']) / 2 / 86400
        pra, pde, dist, Pc, rate = ES.sky(tm.jd, x, t0, C); ww, VV = np.linalg.eigh(Pc); maj = VV[:, 1]; mnr = VV[:, 0]; c = np.cos(np.radians(pde))
        bad = ~np.isfinite(raw) | (dq != 0); data = np.where(~np.isfinite(raw), np.nanmedian(raw), raw); bk = sep.Background(data, mask=bad, bw=128, bh=128); sub = data - bk.back(); rms = float(bk.globalrms); gain = float(np.clip(np.median(bk.back()) / rms ** 2, 0.5, 10))
        o = sep.extract(sub, 5.0, err=rms, minarea=5); fw = float(E.get('FWHM', 4.5)); flux, ferr, _ = sep.sum_circle(sub, o['x'], o['y'], 1.2 * fw, err=rms, gain=gain)
        xi = np.clip(np.round(o['x']).astype(int), 2, raw.shape[1] - 3); yi = np.clip(np.round(o['y']).astype(int), 2, raw.shape[0] - 3)
        flag = np.array([dq[b - 2:b + 3, a - 2:a + 3].max() for a, b in zip(xi, yi)]); ra, de = w.all_pix2world(o['x'], o['y'], 0)
        dE = (ra - pra) * c * 3600; dN = (de - pde) * 3600; al = dE * maj[0] + dN * maj[1]; ac = dE * mnr[0] + dN * mnr[1]
        g = fetch.gaia(*map(float, w.all_pix2world(raw.shape[1] / 2, raw.shape[0] / 2, 0)), 0.19, f'{expnum}_{ccd}'); filt = P['FILTER'][:1]
        zps = []
        for k in range(len(g)):
            if not (17.3 < g['phot_g_mean_mag'][k] < 20.0 and 0.5 < g['bp_rp'][k] < 2.5): continue
            d = np.hypot((ra - g['ra'][k]) * c, de - g['dec'][k]) * 3600; q = d.argmin()
            if d[q] < 0.8 and flux[q] > 0 and flag[q] == 0: zps.append(g['phot_g_mean_mag'][k] + np.polyval(ES.G2D[filt]['poly'], g['bp_rp'][k]) + 2.5 * np.log10(flux[q]))
        zp = float(np.median(zps)) if zps else np.nan; size = 2 * np.sqrt(np.log(2) * (o['a'] ** 2 + o['b'] ** 2)) / fw
        gsep = np.array([np.min(np.hypot((g['ra'] - r_) * c, g['dec'] - d_)) * 3600 if len(g) else 99 for r_, d_ in zip(ra, de)])
        for q in range(len(o)):
            if abs(al[q]) > L or abs(ac[q]) > 3 * np.sqrt(ww[0]) + 30: continue
            S.append(dict(name=name, ccd=ccd, expnum=expnum, layer=layer, x=float(o['x'][q]), y=float(o['y'][q]), ra=float(ra[q]), dec=float(de[q]), sn=float(flux[q] / ferr[q]), mag=float(zp - 2.5 * np.log10(max(flux[q], 1e-3))), flag=int(flag[q]), size=float(size[q]),
                          gaia_sep=float(gsep[q]), along=float(al[q]), across=float(ac[q]), mjd=float(tm.mjd), filter=filt, rate=rate, fwhm_px=fw))
        print('   %s %s %s: %d sources in the strip, zp %.2f, S/N 5 limit about mag %.1f' % (name, ccd, filt, sum(1 for s in S if s['ccd'] == ccd and s['name'] == name), zp, zp - 2.5 * np.log10(5 * rms * np.sqrt(np.pi) * 1.2 * fw)), flush=True)
    return S
if __name__ == '__main__':
    x, t0, C = ES.load_orbit(); names = sys.argv[1:]; ALL = {}
    for n in names:
        ch, L = chips_for(n, x, t0, C); print(n, 'strip half-length %.0f arcsec; chips:' % L, sorted(c[1] for c in ch), flush=True); ALL[n] = sources(n, ch, x, t0, C, L)
    out = []
    for a, b in itertools.combinations(names, 2):
        A = ALL[a]; B = ALL[b]
        if not A or not B: continue
        dt = (B[0]['mjd'] - A[0]['mjd']) * 24; shift = np.array(A[0]['rate']) * dt; cdec = np.cos(np.radians(A[0]['dec']))
        rb = np.array([s['ra'] for s in B]); db = np.array([s['dec'] for s in B]); ra_ = np.array([s['ra'] for s in A]); da = np.array([s['dec'] for s in A])
        def moving(S, r2, d2): return [s for s in S if s['flag'] == 0 and s['gaia_sep'] > 1.5 and s['sn'] >= 10 and np.min(np.hypot((r2 - s['ra']) * cdec, d2 - s['dec'])) * 3600 > 0.8]
        MA = moving(A, rb, db); MB = moving(B, ra_, da); tol = max(0.6, 0.2 * np.hypot(*shift)); n = 0
        print('%s -> %s: dt %.3f h, predicted shift E %+.2f N %+.2f arcsec; unmatched clean sources S/N>=10: %d and %d' % (a, b, dt, *shift, len(MA), len(MB)), flush=True)
        for s in MA:
            for q in MB:
                d = np.array([(q['ra'] - s['ra']) * cdec * 3600, (q['dec'] - s['dec']) * 3600])
                if np.hypot(*(d - shift)) < tol:
                    n += 1; out.append(dict(a=s, b=q, shift=d.tolist(), pred_shift=shift.tolist(), dt_h=dt))
                    print('   PAIR: %s %s S/N %.0f mag %.2f size %.2f (%.6f %+.6f)  ->  %s %s S/N %.0f mag %.2f size %.2f (%.6f %+.6f); shift E %+.2f N %+.2f; along %+.0f across %+.0f arcsec' % (s['ccd'], s['filter'], s['sn'], s['mag'], s['size'], s['ra'], s['dec'], q['ccd'], q['filter'], q['sn'], q['mag'], q['size'], q['ra'], q['dec'], *d, s['along'], s['across']), flush=True)
        print('   pairs:', n)
    json.dump(dict(names=names, pairs=out, n_sources={k: len(v) for k, v in ALL.items()}), open(ES.OUT + 'pairs_' + '_'.join(n[4:] for n in names) + os.environ.get('TAG', '') + '.json', 'w'), indent=1)
