"""Session R, own measurement of "peak 2" in single CFHT MegaPrime 'p' images (second, separate code).
Per exposure: chip pixels from a CADC cutout; own source detection; Gaia DR3 moved to the date; robust match (offset histogram,
then iterated polynomial fits); star centroids and object with the same fixed-width Gaussian; quadratic tie (cubic as a check);
multi-source fit where a fixed star is close. Reused from my S13 review: gfit (single Gaussian), gaia_at_epoch, tangent-plane formulas.
Nothing from review/peak2/cfht/ is used except the exposure list and rounded places (images.json)."""
import sys, os, json, time, warnings, pickle, numpy as np, sep, requests
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter, maximum_filter, binary_dilation
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, '/home/user/tess-moving-objects/review/s13')
import measure as s13          # my own S13 routines: gfit, gaia_at_epoch, tan_fwd, tan_inv
D = '/home/user/work-r/cfht2/dl/'; OUT = '/home/user/work-r/cfht2/out/'
UA = {'User-Agent': 'astro-research-client/1.0'}
PX = 0.187; AS = 3600.0
CHIP = {'10383': 'ccd27', '10382': 'ccd27', '111897': 'ccd01', '11190': 'ccd01', '11191': 'ccd01', '11194': 'ccd18'}

def gaia_field(ra, dec, rad, tag):
    f = D + f'gaia_{tag}.csv'
    if not os.path.exists(f) or os.path.getsize(f) < 2000:
        cols = "source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,phot_g_mean_mag,bp_rp,ruwe"
        q = f"SELECT {cols} FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.5f},{dec:.5f},{rad:.4f}))"
        err = None
        for k in range(8):
            try:
                r = requests.post('https://gea.esac.esa.int/tap-server/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), headers=UA, timeout=180)
                if r.status_code == 200 and r.text.startswith('source_id'): open(f, 'w').write(r.text); break
                err = r.status_code
            except Exception as e: err = e
            time.sleep(20)
        else: raise RuntimeError(f'Gaia archive failed: {err}')
    g = np.genfromtxt(f, delimiter=',', names=True, dtype=None, encoding='utf-8')
    return g[np.isfinite(g['pmra'])]

def chip_of(obs):
    for k, v in CHIP.items():
        if obs.startswith(k): return v
    raise KeyError(obs)

def poly_design(u, v, order):
    cols = [np.ones_like(u)]
    for n in range(1, order + 1):
        for i in range(n + 1): cols.append(u ** (n - i) * v ** i)
    return np.array(cols).T

class Exposure:
    """one chip of one exposure with its own tie to Gaia"""
    def __init__(self, obs, ra0, de0, chip=None, verbose=True):
        self.obs, self.ra0, self.de0 = obs, ra0, de0
        h = fits.open(D + obs + 'p_cut.fits'); chip = chip or chip_of(obs)
        names = [e.header.get('EXTNAME') for e in h]
        # the chip that holds the place by the header WCS (shifted by up to 26 arcsec, so a margin is kept); the given chip name is checked
        e = h[names.index(chip)]; H = e.header; self.H = H; self.P = h[0].header; self.chip = chip
        raw = e.data.astype(np.float32); self.shape = raw.shape
        self.exptime = float(H['EXPTIME']); self.mjd_start = float(H['MJD-OBS']); self.mid_mjd = self.mjd_start + self.exptime / 2 / 86400
        t2 = Time(str(H['DATE-OBS']).strip() + 'T' + str(H['UTC-OBS']).strip(), scale='utc')
        self.time_check_s = float((Time(self.mjd_start, format='mjd', scale='utc') - t2).sec)
        self.band = str(H.get('FILTER', '?'))[:1]; self.gain = float(H.get('GAIN', 1.6)); sat = float(H.get('SATURATE', 65000))
        bad = ~np.isfinite(raw) | (raw > 0.85 * sat)
        bad = binary_dilation(bad, iterations=2)
        colmed = np.nanmedian(raw[::16], axis=0); gm = np.nanmedian(colmed); badcol = (colmed < 0.5 * gm) | (colmed > 2 * gm) | ~np.isfinite(colmed)
        bad |= badcol[None, :]; bad |= (raw == 0)
        self.bad = bad
        data = np.where(bad, np.nanmedian(raw[~bad]), raw).astype(np.float32)
        bk = sep.Background(data, mask=bad, bw=96, bh=96); self.sub = data - bk.back(); self.rms = float(bk.globalrms); self.sky = float(np.median(bk.back()))
        self.det = sep.extract(self.sub, 4.0, err=self.rms, mask=bad, minarea=5)
        self.wcs = WCS(H)
        self.t_mid = Time(self.mid_mjd, format='mjd', scale='utc')
        self._tie(verbose)

    def _tie(self, verbose):
        g = gaia_field(self.ra0, self.de0, 0.16, f'{self.ra0:.2f}_{self.de0:.2f}')
        gra, gde, gera, gede, dt = s13.gaia_at_epoch(g, self.t_mid.jd)
        xi, eta = s13.tan_fwd(gra, gde, self.ra0, self.de0)
        px, py = self.wcs.all_world2pix(gra, gde, 0)
        ny, nx = self.shape; det = self.det
        # --- robust zero point: histogram of (detection - header prediction) for stars within 4 arcmin of the place
        near = (np.hypot(xi, eta) < 240) & (px > -200) & (px < nx + 200) & (py > -200) & (py < ny + 200)
        dx = det['x'][None, :] - px[near][:, None]; dy = det['y'][None, :] - py[near][:, None]
        m = (abs(dx) < 260) & (abs(dy) < 260)
        Hh, xe, ye = np.histogram2d(dx[m], dy[m], bins=104, range=[[-260, 260], [-260, 260]])
        Hs = gaussian_filter(Hh, 0.7)
        p0 = self.wcs.all_world2pix(self.ra0, self.de0, 0); cx0, cy0 = float(p0[0]), float(p0[1])
        un, vn = (px - cx0) / 1000.0, (py - cy0) / 1000.0
        def grow(ox, oy):
            qx, qy = px + ox, py + oy; order = 1
            # header pixel -> detected pixel: linear first, then quadratic, with a growing radius and a shrinking tolerance
            for rad_as, order, tol in ((240, 1, 6.0), (240, 1, 4.0), (330, 1, 4.0), (330, 2, 3.0), (420, 2, 3.0), (420, 2, 2.5), (420, 2, 2.0), (420, 2, 2.0)):
                sel = np.where((np.hypot(xi, eta) < rad_as) & (qx > 5) & (qx < nx - 5) & (qy > 5) & (qy < ny - 5))[0]
                d2 = np.hypot(det['x'][None, :] - qx[sel][:, None], det['y'][None, :] - qy[sel][:, None]); k = d2.argmin(1); ok = d2[np.arange(len(sel)), k] < tol
                if ok.sum() < 10: break
                M = poly_design(un[sel][ok], vn[sel][ok], order); Mall = poly_design(un, vn, order)
                tx, ty = det['x'][k[ok]], det['y'][k[ok]]; good = np.ones(len(tx), bool)
                for _ in range(4):          # robust: pairs far from the fitted map (chance matches) are dropped and the map refitted
                    ax_ = np.linalg.lstsq(M[good], tx[good], rcond=None)[0]; ay_ = np.linalg.lstsq(M[good], ty[good], rcond=None)[0]
                    rr_ = np.hypot(M @ ax_ - tx, M @ ay_ - ty); lim = max(0.4, 3 * 1.48 * np.median(rr_[good])); g2 = rr_ < lim
                    if g2.sum() < 10 or (g2 == good).all(): break
                    good = g2
                qx = Mall @ ax_; qy = Mall @ ay_
            sel = np.where((np.hypot(xi, eta) < 420) & (qx > 5) & (qx < nx - 5) & (qy > 5) & (qy < ny - 5))[0]
            d2 = np.hypot(det['x'][None, :] - qx[sel][:, None], det['y'][None, :] - qy[sel][:, None]); k = d2.argmin(1); ok = d2[np.arange(len(sel)), k] < 2.0
            pairs = [(int(s_), int(kk)) for s_, kk, o in zip(sel, k, ok) if o]
            return pairs, qx, qy, order, len(sel), (ox, oy)
        # the three highest peaks of the offset histogram are each tried; the one that ends with the most matched stars is kept
        tries = []; Hc = Hs.copy()
        for _ in range(3):
            i, j = np.unravel_index(Hc.argmax(), Hc.shape); ox, oy = xe[i] + 2.5, ye[j] + 2.5
            mm = m & (abs(dx - ox) < 8) & (abs(dy - oy) < 8)
            if mm.sum() >= 5: tries.append(grow(float(np.median(dx[mm])), float(np.median(dy[mm]))))
            Hc[max(0, i - 3):i + 4, max(0, j - 3):j + 4] = 0
        pairs, qx, qy, order, nreach, (ox, oy) = max(tries, key=lambda t: len(t[0]))
        self.hdr_offset_px = [ox, oy]; self.hist_peak = [float(Hh.max()), float(len(tries))]
        sel = np.arange(nreach)
        self.n_gaia_in_reach = int(len(sel))
        # --- PSF width from bright clean stars
        sig0 = 0.75 / PX / 2.355; sigs = []
        iso = lambda q: (np.hypot(det['x'] - det['x'][q], det['y'] - det['y'][q]) < 14).sum() == 1
        for s, q in pairs:
            if det['peak'][q] > 40 * self.rms and iso(q):
                f = s13.gfit(self.sub, self.bad, det['x'][q], det['y'][q], sig0, self.rms, self.gain, half=9, free_sig=True)
                if f and 0.8 < f['sig'] < 5: sigs.append(f['sig'])
        self.sig = float(np.median(sigs)) if len(sigs) >= 3 else sig0; self.n_psf = len(sigs)
        # --- star centroids with the estimator used for the object
        S = []
        for s, q in pairs:
            if not iso(q): continue
            f = s13.gfit(self.sub, self.bad, det['x'][q], det['y'][q], self.sig, self.rms, self.gain, lock=3.0)
            if f is None or f['amp'] < 8 * f['eamp']: continue
            S.append((s, f['x'], f['y'], f['ex'], f['ey'], f['amp']))
        S = np.array(S); si = S[:, 0].astype(int)
        self.sx, self.sy, self.sex, self.sey, self.samp = S[:, 1], S[:, 2], S[:, 3], S[:, 4], S[:, 5]
        self.sxi, self.seta = xi[si], eta[si]; self.sgerr = np.hypot(gera[si], gede[si]) / np.sqrt(2); self.sG = g['phot_g_mean_mag'][si]; self.scol = g['bp_rp'][si]
        self.gaia_dt = float(dt)
        # reference pixel: the rounded place through the linear map
        M0 = poly_design(np.array([0.0]), np.array([0.0]), order); iq = int(np.argmin(np.hypot(xi, eta)))   # reference pixel: the rounded place through the last pixel map
        self.x0 = float(qx[iq] - (px[iq] - cx0)); self.y0 = float(qy[iq] - (py[iq] - cy0))
        self.tie_radius_as = 300.0 if (np.hypot(self.sxi, self.seta) < 300).sum() >= 60 else 420.0     # 5 arcmin; 7 arcmin if fewer than 60 stars
        self.fits = {o: self._polyfit(o) for o in (1, 2, 3)}
        f2 = self.fits[2]; fin = np.isfinite(self.scol) & f2['keep']       # colour (differential refraction) trend of the tie residuals
        self.colour_slope = [float(np.polyfit(self.scol[fin], f2['rx'][fin], 1)[0]), float(np.polyfit(self.scol[fin], f2['ry'][fin], 1)[0])] if fin.sum() > 10 else [0.0, 0.0]
        self.star_colour_median = float(np.median(self.scol[fin])) if fin.any() else None; self.airmass = float(self.P.get('AIRMASS', np.nan))
        if verbose:
            f2 = self.fits[2]
            print('%s %s %s mid MJD %.6f exptime %.1f  hdr offset px %.1f %.1f (= %.1f arcsec)  hist peak %d  psf fwhm %.2f arcsec  stars %d (radius %.0f arcmin), quadratic tie n %d rms %.3f %.3f arcsec, err at object %.3f' % (
                self.obs, self.chip, self.band, self.mid_mjd, self.exptime, *self.hdr_offset_px, np.hypot(*self.hdr_offset_px) * PX, self.hist_peak[0], self.sig * 2.355 * PX, len(self.sx), self.tie_radius_as / 60, f2['n'], f2['rmsx'], f2['rmsy'], f2['err0']), flush=True)

    def _polyfit(self, order):
        u = (self.sx - self.x0) * PX / 60; v = (self.sy - self.y0) * PX / 60          # arcmin
        Am = poly_design(u, v, order); cen = np.hypot(self.sex, self.sey) / np.sqrt(2) * PX
        rad = np.hypot(self.sxi, self.seta); inr = rad < self.tie_radius_as
        keep = inr.copy(); floor = 0.01
        for it in range(15):
            s2 = cen ** 2 + self.sgerr ** 2 + floor ** 2; w = 1 / s2
            Aw = Am[keep] * w[keep, None]; N = Aw.T @ Am[keep]; Ni = np.linalg.inv(N)
            cx = Ni @ Aw.T @ self.sxi[keep]; cy = Ni @ Aw.T @ self.seta[keep]
            rx = self.sxi - Am @ cx; ry = self.seta - Am @ cy; n = keep.sum(); npar = Am.shape[1]
            chi2 = ((rx[keep] ** 2 + ry[keep] ** 2) / s2[keep]).sum() / max(1, 2 * n - 2 * npar)
            grow = chi2 > 1.05 and it < 14
            if grow: floor = np.sqrt(floor ** 2 + (chi2 - 1) * np.median(s2[keep]))
            rr = np.hypot(rx, ry)
            new = rr < (max(0.3, 3 * 1.48 * np.median(rr[keep])) if it < 2 else 3.0 * np.sqrt(2 * s2))
            if (new == keep).all() and not grow: break
            new &= inr
            if new.sum() >= npar + 6: keep = new
        return dict(order=order, cx=cx, cy=cy, Ni=Ni * max(1.0, chi2), n=int(keep.sum()), rmsx=float(np.sqrt((rx[keep] ** 2).mean())), rmsy=float(np.sqrt((ry[keep] ** 2).mean())), floor=float(floor),
                    chi2r=float(chi2), err0=float(np.sqrt(Ni[0, 0] * max(1.0, chi2))), keep=keep, rx=rx, ry=ry, rmax=float(np.hypot(self.sxi, self.seta)[keep].max() / 60))

    def pix2sky(self, x, y, order=2):
        f = self.fits[order]; g = poly_design(np.atleast_1d((x - self.x0) * PX / 60.0), np.atleast_1d((y - self.y0) * PX / 60.0), order)
        xi = g @ f['cx']; eta = g @ f['cy']; ra, de = s13.tan_inv(xi, eta, self.ra0, self.de0)
        err = np.sqrt(np.einsum('ij,jk,ik->i', g, f['Ni'], g))
        return ra, de, err

    def jac(self, x, y):
        """sky change (arcsec, east and north) per pixel in x and y at (x, y)"""
        r0, d0, _ = self.pix2sky(x, y); r1, d1, _ = self.pix2sky(x + 1, y); r2, d2, _ = self.pix2sky(x, y + 1); c = np.cos(np.radians(d0[0]))
        return np.array([[(r1[0] - r0[0]) * c * AS, (r2[0] - r0[0]) * c * AS], [(d1[0] - d0[0]) * AS, (d2[0] - d0[0]) * AS]])

    def sky2pix(self, ra, de):
        x, y = self.x0, self.y0
        for _ in range(6):
            r, d, _ = self.pix2sky(x, y); c = np.cos(np.radians(de)); res = np.array([(ra - r[0]) * c * AS, (de - d[0]) * AS])
            dxy = np.linalg.solve(self.jac(x, y), res); x, y = x + dxy[0], y + dxy[1]
        return float(x), float(y)

    def snmap(self, x, y, half=45):
        xi, yi = int(round(x)), int(round(y)); y0, y1, x0, x1 = max(0, yi - half), min(self.shape[0], yi + half + 1), max(0, xi - half), min(self.shape[1], xi + half + 1)
        st = np.where(self.bad[y0:y1, x0:x1], 0, self.sub[y0:y1, x0:x1]).astype(float)
        sm = gaussian_filter(st, self.sig); nsm = 1.48 * np.median(abs(sm - np.median(sm))); return (sm - np.median(sm)) / nsm, st, x0, y0

    def peaks(self, x, y, rad_as, thresh=3.5):
        sn, st, x0, y0 = self.snmap(x, y); yy, xx = np.mgrid[y0:y0 + sn.shape[0], x0:x0 + sn.shape[1]]; rr = np.hypot(xx - x, yy - y) * PX
        pk = (sn == maximum_filter(sn, 5)) & (sn > thresh) & (rr < rad_as)
        return sorted([(float(sn[a, b]), int(xx[a, b]), int(yy[a, b]), float(rr[a, b])) for a, b in zip(*np.where(pk))], reverse=True)

    def local_rms(self, x, y):
        sn, st, x0, y0 = self.snmap(x, y); return float(1.48 * np.median(abs(st - np.median(st))))

    def mfit(self, comps, half_pad=None):
        """several Gaussians of the star width plus one flat background, fitted together.
        comps: list of dict(x, y, free=True/False). Returns list of dict(x, y, amp, ex, ey, eamp) and chi2r."""
        sig = self.sig; pad = half_pad or int(np.ceil(3.2 * sig))
        xs = [c['x'] for c in comps]; ys = [c['y'] for c in comps]
        x0, x1 = int(np.floor(min(xs))) - pad, int(np.ceil(max(xs))) + pad + 1; y0, y1 = int(np.floor(min(ys))) - pad, int(np.ceil(max(ys))) + pad + 1
        if x0 < 0 or y0 < 0 or x1 > self.shape[1] or y1 > self.shape[0]: return None
        s = self.sub[y0:y1, x0:x1].astype(float); b = self.bad[y0:y1, x0:x1]; yy, xx = np.mgrid[y0:y1, x0:x1]; ok = ~b
        if ok.sum() < 0.8 * ok.size: return None
        noise = self.local_rms(np.mean(xs), np.mean(ys))
        idx = []; p0 = []; lo = []; hi = []
        for c in comps:
            a0 = max(float(s[int(np.clip(round(c['y']) - y0, 0, s.shape[0] - 1)), int(np.clip(round(c['x']) - x0, 0, s.shape[1] - 1))]), 2 * noise)
            if c.get('free', True): idx.append((len(p0), len(p0) + 1, len(p0) + 2)); p0 += [c['x'], c['y'], a0]; lo += [c['x'] - 3, c['y'] - 3, -np.inf]; hi += [c['x'] + 3, c['y'] + 3, np.inf]
            else: idx.append((None, None, len(p0))); p0 += [a0 if not c.get('forced') else 0.0]; lo += [-np.inf]; hi += [np.inf]
        p0.append(float(np.median(s[ok]))); lo.append(-np.inf); hi.append(np.inf)
        def model(p, with_bkg=True):
            m = np.zeros_like(s)
            for c, (ix, iy, ia) in zip(comps, idx):
                cx = p[ix] if ix is not None else c['x']; cy = p[iy] if iy is not None else c['y']
                m += p[ia] * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * sig * sig))
            return m + (p[-1] if with_bkg else 0)
        p = np.array(p0, float); w = np.full(s.shape, 1 / noise)
        for it in range(2):
            try: r = least_squares(lambda q: ((model(q) - s) * w)[ok], p, bounds=(lo, hi), x_scale='jac')
            except Exception: return None
            p = r.x; w = 1 / np.sqrt(noise ** 2 + np.clip(model(p, False), 0, None) / self.gain)
        try: cov = np.linalg.inv(r.jac.T @ r.jac)
        except Exception: return None
        chi2r = float((r.fun ** 2).sum() / max(1, ok.sum() - len(p))); e = np.sqrt(np.diag(cov) * max(1.0, chi2r)); out = []
        for c, (ix, iy, ia) in zip(comps, idx):
            out.append(dict(x=float(p[ix]) if ix is not None else c['x'], y=float(p[iy]) if iy is not None else c['y'], amp=float(p[ia]), eamp=float(e[ia]),
                            ex=float(e[ix]) if ix is not None else 0.0, ey=float(e[iy]) if iy is not None else 0.0, free=c.get('free', True)))
        return dict(comps=out, chi2r=chi2r, noise=noise, npix=int(ok.sum()), box=[x0, x1, y0, y1])

    def forced(self, ra, de):
        """amplitude of a star-width Gaussian fixed at the sky place, fitted together with every detected peak within 6 arcsec
        (free), so that a neighbour's wing is not counted. Returns S/N and neighbours."""
        x, y = self.sky2pix(ra, de)
        if not (12 < x < self.shape[1] - 12 and 12 < y < self.shape[0] - 12): return dict(obs=self.obs, note='place not on the chip')
        nb = [p for p in self.peaks(x, y, 6.0, 4.0) if p[3] > 0.6 * self.sig * 2.355 * PX]
        comps = [dict(x=x, y=y, free=False, forced=True)] + [dict(x=p[1], y=p[2]) for p in nb[:3]]
        f = self.mfit(comps)
        if f is None: return dict(obs=self.obs, note='fit failed (masked or edge)')
        c = f['comps'][0]; sn, _, x0, y0 = self.snmap(x, y)
        return dict(obs=self.obs, band=self.band, mid_mjd=self.mid_mjd, forced_sn=c['amp'] / c['eamp'], n_neighbours=len(comps) - 1, neighbours_arcsec=[round(p[3], 2) for p in nb[:3]],
                    smoothed_sn_at_place=float(sn[int(round(y)) - y0, int(round(x)) - x0]), fwhm_arcsec=self.sig * 2.355 * PX)

_cache = {}
def exposure(obs, ra0, de0):
    if obs not in _cache: _cache[obs] = Exposure(obs, ra0, de0)
    return _cache[obs]
