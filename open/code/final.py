"""Final places for the signals seen again, in the layout of link/positions.json (branch link-1). Gaussian of the chip's star width fitted at the place,
tied to Gaia DR3 stars of the chip (proper motions carried to the date; linear plate correction), magnitude against NSC DR2 or Pan-STARRS stars through the table zero point.
final.py NAME NO LIST.json ; LIST = [[image key, chip, expnum, band, ra, dec], ...]"""
import sys, os, json, csv, io, time, numpy as np, decam
from astropy.time import Time
name, no, lf = sys.argv[1:4]; L = json.load(open(lf)); W = os.environ['OPEN_WORK']; out = json.load(open(f'{W}/final_{name}.json')) if os.path.exists(f'{W}/final_{name}.json') else []; done = {p['image'] for p in out}
def gaia(ra, de):
    q = f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.5f},{de:.5f},0.17)) AND phot_g_mean_mag BETWEEN 16.5 AND 20.5 AND pmra IS NOT NULL"
    for u in ('https://gea.esac.esa.int/tap-server/tap/sync',):
        for k in range(4):
            try: t = decam.requests.get(u, params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), headers=decam.UA, timeout=80).text; return np.array([[float(v) for v in r] for r in list(csv.reader(io.StringIO(t)))[1:]])
            except Exception as e: err = e; time.sleep(4 * (k + 1))
    raise RuntimeError(repr(err))
for key, cn, ex, b, ra, de in L:
    if key in done: continue
    try:
        C = decam.Chip(f'decam-{ex}-{cn}', 25.); C.zp = decam.zeropoint(C, b); ny, nx = C.a.shape; G = gaia(*C.sky(nx / 2, ny / 2)); dt = 2000 + (C.mjd - 51544.5) / 365.25 - 2016.; gr = G[:, 0] + G[:, 2] * dt / 3.6e6 / np.cos(np.radians(G[:, 1])); gd = G[:, 1] + G[:, 3] * dt / 3.6e6; xy = C.pix(gr, gd); R = []
        for (x, y), r, d in zip(xy, gr, gd):
            if not (15 < x < nx - 15 and 15 < y < ny - 15): continue
            f = C.fit(x, y)
            if f and np.hypot(f['x'] - x, f['y'] - y) < 3 and abs(f['sig'] / C.sig - 1) < .25 and f['flux'] / C.rms > 100: a, e = C.sky(f['x'], f['y']); R.append([(r - a) * np.cos(np.radians(d)) * 3600, (d - e) * 3600, (f['x'] - nx / 2) / 1000, (f['y'] - ny / 2) / 1000])
        R = np.array(R); k = np.ones(len(R), bool)
        for _ in range(6): H = np.c_[np.ones(len(R)), R[:, 2:]]; B = np.linalg.lstsq(H[k], R[k, :2], rcond=None)[0]; r = R[:, :2] - H @ B; s = 1.4826 * np.median(abs(r[k]), 0) + 1e-3; k = (abs(r) < 3 * s).all(1)
        x, y = C.pix([ra], [de])[0]; f = C.fit(x, y); a, e = C.sky(f['x'], f['y']); h = np.array([1, (f['x'] - nx / 2) / 1000, (f['y'] - ny / 2) / 1000]); c = h @ B; tie = s * np.sqrt(h @ np.linalg.inv(H[k].T @ H[k]) @ h); a += c[0] / 3600 / np.cos(np.radians(e)); e += c[1] / 3600
        i, j = int(round(f['x'])), int(round(f['y'])); sn = float(np.nanmax(C.sn[j - 1:j + 2, i - 1:i + 2])); ce = 1.15 * C.sig * .262 / sn; er = np.sqrt(ce**2 + tie**2 + (.04 if b == 'g' else .02)**2); m = float(C.zp - 2.5 * np.log10(sn * C.sd / C.flux1 / C.exp))
        out.append(dict(image=key, stn='W84', utc_mid=Time(C.mjd, format='mjd').isot + 'Z', ra_deg=round(float(a), 7), dec_deg=round(float(e), 7), rms_ra=round(float(er[0]), 3), rms_dec=round(float(er[1]), 3), sn=round(sn, 1), mag=round(m, 2), mag_err=round(float(np.hypot(1.09 / sn, .1)), 2), band=b, exptime_s=round(C.exp, 1), program=str(C.h.get('PROPID', '')), expnum=str(ex), n_gaia=int(k.sum()), width_ratio=round(f['sig'] / C.sig, 2), telescope='Blanco DECam', chip=cn, fwhm=round(C.fwhm, 2), tie_shift=[round(float(v), 3) for v in c], code2_dra=None, code2_ddec=None)); print(out[-1], flush=True)
    except Exception as x: print(key, 'failed', repr(x)[:200], flush=True)
    json.dump(out, open(f'{W}/final_{name}.json', 'w'), indent=1)
