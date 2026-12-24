#!/usr/bin/env python3
"""Find ground-archive exposures and cutouts for a moving object (worker B).

Input is an orbit (--elements), a JPL name (--name) or a sky position, time and
motion (--motion). Motion is turned into a family of orbits, one per assumed
heliocentric distance, with zero radial speed (Vaisala's assumption).

Exposure lists: CADC SSOIS, which holds ZTF, Pan-STARRS1, DECam, SkyMapper,
CFHT and others. Cutouts: IRSA (ZTF), MAST S3 (Pan-STARRS1 warps, HTTP Range),
SkyMapper SIAP, NOIRLab Data Lab SIA (DECam). See README.md for tests and limits.
"""
import argparse, concurrent.futures as cf, csv, functools, gzip, io, json, math, os, re, sys, threading, time, warnings
import numpy as np, requests
from astropy.coordinates import EarthLocation, SkyCoord, get_body_barycentric_posvel, solar_system_ephemeris
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
import astropy.units as u
from astropy.utils import iers
iers.conf.auto_download = False; iers.conf.auto_max_age = None
warnings.filterwarnings('ignore')

GM = 0.01720209895 ** 2            # AU^3 / day^2
C = 173.1446327                    # AU / day
EPS = math.radians(84381.448 / 3600)
ROT = np.array([[1, 0, 0], [0, math.cos(EPS), math.sin(EPS)], [0, -math.sin(EPS), math.cos(EPS)]])
UA = {'User-Agent': 'python-requests'}
SSOIS = 'https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/ssos/ssosclf.pl'
WANT = {'ZTF': 'ztf', 'Pan-STARRS1': 'ps1', 'CTIO-4m/DECam': 'decam', 'Skymapper': 'skymapper',
        'CFHT/MegaCam': 'cfht', 'Subaru/HSC': 'hsc'}


_tl = threading.local()


def get(url, params=None, timeout=60, tries=3, **k):
    err, hd = None, {**UA, **k.pop('headers', {})}
    if not hasattr(_tl, 's'): _tl.s = requests.Session()      # one kept-open connection per thread
    for i in range(tries):
        try:
            r = _tl.s.get(url, params=params, timeout=(10, timeout), headers=hd, **k)
            if r.status_code < 500:
                r.raise_for_status()
                return r
            err = f'HTTP {r.status_code}'
        except requests.HTTPError:
            raise
        except requests.RequestException as e:
            err = type(e).__name__; _tl.s = requests.Session()
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f'{url.split("?")[0]}: {err}')


# ---------- orbits ----------
def earth(mjd):
    """Heliocentric equatorial position and velocity of Earth, AU and AU/day. mjd is UTC."""
    t = Time(mjd, format='mjd', scale='utc').tdb
    p, v = get_body_barycentric_posvel('earth', t)
    s, w = get_body_barycentric_posvel('sun', t)
    return (p - s).xyz.to_value(u.au).T, (v - w).xyz.to_value(u.au / u.day).T


def state_to_elements(r, v, epoch):
    """Equatorial heliocentric state to ecliptic elements (degrees), epoch as MJD."""
    r, v = ROT @ r, ROT @ v
    h = np.cross(r, v); R = np.linalg.norm(r)
    a = 1 / (2 / R - v @ v / GM)
    ev = np.cross(v, h) / GM - r / R; e = np.linalg.norm(ev)
    inc = math.acos(h[2] / np.linalg.norm(h)); n = np.array([-h[1], h[0], 0.]); N = np.linalg.norm(n)
    node = math.atan2(n[1], n[0]) % (2 * math.pi)
    peri = math.atan2(np.cross(n, ev) @ h / np.linalg.norm(h), n @ ev) % (2 * math.pi)
    if a <= 0 or e >= 1:
        raise ValueError('unbound')
    E = math.atan2(r @ v / math.sqrt(GM * a), 1 - R / a)
    M = (E - e * math.sin(E)) % (2 * math.pi)
    d = math.degrees
    return dict(epoch=epoch, a=a, e=e, i=d(inc), node=d(node), peri=d(peri), M=d(M))


def helio(el, mjd):
    mjd = np.atleast_1d(np.asarray(mjd, float))
    e, a = el['e'], el['a']
    M = np.radians(el['M']) + math.sqrt(GM / a ** 3) * (mjd - el['epoch'])
    E = M + e * np.sin(M)
    for _ in range(50):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x, y = a * (np.cos(E) - e), a * math.sqrt(1 - e * e) * np.sin(E)
    w, O, i = (math.radians(el[k]) for k in ('peri', 'node', 'i'))
    P = np.array([math.cos(O) * math.cos(w) - math.sin(O) * math.sin(w) * math.cos(i),
                  math.sin(O) * math.cos(w) + math.cos(O) * math.sin(w) * math.cos(i), math.sin(w) * math.sin(i)])
    Q = np.array([-math.cos(O) * math.sin(w) - math.sin(O) * math.cos(w) * math.cos(i),
                  -math.sin(O) * math.sin(w) + math.cos(O) * math.cos(w) * math.cos(i), math.cos(w) * math.sin(i)])
    return (np.outer(x, P) + np.outer(y, Q)) @ ROT      # row vectors, ecliptic to equatorial


@functools.lru_cache(64)
def topo(site, mjd):
    la, lo, h = SITES[site]
    p, _ = EarthLocation.from_geodetic(lo * u.deg, la * u.deg, h * u.m).get_gcrs_posvel(Time(np.array(mjd), format='mjd', scale='utc'))
    return p.xyz.to_value(u.au).T


SITES = dict(ztf=(33.3563, -116.8650, 1712.))


def ephem(el, mjd, site=None):
    """Two-body astrometric RA, Dec (deg) and distance (AU), from Earth's centre or from a named observatory."""
    mjd = np.atleast_1d(np.asarray(mjd, float))
    ob = earth(mjd)[0].reshape(-1, 3)
    if site: ob = ob + topo(site, tuple(mjd))
    lt = np.zeros(len(mjd))
    for _ in range(3):
        d = helio(el, mjd - lt) - ob; D = np.linalg.norm(d, axis=1); lt = D / C
    return np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360, np.degrees(np.arcsin(d[:, 2] / D)), D


def orbit_from_motion(ra, dec, mjd, rate, pa, r):
    """Orbit with heliocentric distance r (AU), zero radial speed. rate arcsec/h, pa deg E of N."""
    a, d, p = map(math.radians, (ra, dec, pa))
    L = np.array([math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d)])
    e_a = np.array([-math.sin(a), math.cos(a), 0]); e_d = np.array([-math.sin(d) * math.cos(a), -math.sin(d) * math.sin(a), math.cos(d)])
    w = math.radians(rate * 24 / 3600) * (math.sin(p) * e_a + math.cos(p) * e_d)
    X, V = (q.reshape(3) for q in earth(mjd))
    b = X @ L; D = -b + math.sqrt(b * b - X @ X + r * r)
    rv = X + D * L
    # light time: observed rate refers to the retarded time; v = V + D w + Ddot L, r.v = 0
    Dd = -(rv @ (V + D * w)) / (rv @ L)
    vv = V + (D * w + Dd * L)
    vv = V + (vv - V) + (vv @ L - V @ L) / C * vv       # first-order (1 + Ddot/c) factor
    return state_to_elements(rv, vv, mjd - D / C)


def jpl_elements(name, mjd):
    q = dict(format='json', COMMAND=f"'{name};'", EPHEM_TYPE="'ELEMENTS'", CENTER="'@10'", TLIST=f"'{mjd + 2400000.5}'",
             TLIST_TYPE="'JD'", REF_PLANE="'ECLIPTIC'", REF_SYSTEM="'ICRF'", OUT_UNITS="'AU-D'", CSV_FORMAT="'YES'")
    s = get('https://ssd.jpl.nasa.gov/api/horizons.api', q).json()['result']
    if '$$SOE' not in s:
        raise RuntimeError('Horizons gave no elements: ' + s[:300])
    f = [x.strip() for x in s.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')]
    jd, _, e, q_, i, node, peri, tp, n, M, nu, a = f[:12]
    return dict(epoch=float(jd) - 2400000.5, a=float(a), e=float(e), i=float(i), node=float(node), peri=float(peri), M=float(M))


def jpl_radec(name, mjds, center='500@399'):
    """RA, Dec from Horizons (geocentric by default) at up to 40 times per call."""
    out = []
    mjds, back = np.unique(np.round(np.asarray(mjds, float), 7), return_inverse=True)   # Horizons wants rising, distinct times
    for k in range(0, len(mjds), 40):
        q = dict(format='json', COMMAND=f"'{name};'", EPHEM_TYPE="'OBSERVER'", CENTER=f"'{center}'", QUANTITIES="'1,3,9'",
                 TLIST="'" + ' '.join(f'{m + 2400000.5:.7f}' for m in mjds[k:k + 40]) + "'", TLIST_TYPE="'JD'",
                 ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'", EXTRA_PREC="'YES'")
        s = get('https://ssd.jpl.nasa.gov/api/horizons.api', q).json()['result']
        if '$$SOE' not in s: raise RuntimeError('Horizons: ' + s[-300:])
        for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines():
            f = l.split(',')
            out.append([float(f[3]), float(f[4]), float(f[5]), float(f[6]), float(f[7]) if f[7].strip() not in ('n.a.', '') else math.nan])
    return np.array(out)[back]       # RA, Dec, dRA*cosDec "/h, dDec "/h, V


# ---------- exposures ----------
def exposures(el, start, stop):
    """All SSOIS exposures of the wanted archives between two MJDs."""
    d = lambda m: Time(m, format='mjd').to_datetime().strftime('%Y %m %d')
    p = dict(lang='en', search='orbel', epoch=f"{el['epoch'] + 2400000.5:.5f}", a=f"{el['a']:.7f}", e=f"{el['e']:.7f}",
             i=f"{el['i']:.6f}", longi=f"{el['node']:.6f}", peri=f"{el['peri']:.6f}", anom=f"{el['M']:.6f}",
             epoch1=d(start), epoch2=d(stop + 1), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
    s = get(SSOIS, p, timeout=90).text
    if not s.startswith('Image'):
        raise RuntimeError('SSOIS: ' + s[:200])
    rows = []
    for r in csv.DictReader(io.StringIO(s), delimiter='\t'):
        a = WANT.get(r['Telescope/Instrument'])
        if a and start <= float(r['MJD']) <= stop:
            rows.append(dict(archive=a, image=r['Image'].split()[0], mjd=float(r['MJD']), filt=r['Filter'],
                             exptime=float(r['Exptime'] or 0), ra=float(r['Object_RA']), dec=float(r['Object_Dec'])))
    seen, out = set(), []
    for r in sorted(rows, key=lambda r: r['mjd']):
        if r['archive'] == 'decam':          # same exposure appears raw and in several reductions
            m = re.match(r'(c4d_\d{6}_\d{6})', r['image']); k = m.group(1) if m else r['image']
            if k in seen: continue
            seen.add(k)
        out.append(r)
    return out


def ztf_irsa(el, start, stop, step=3.):
    """ZTF exposures from IRSA itself, one query per time block at the predicted place. CADC misses some."""
    t = np.arange(start + step / 2, stop, step); ra, dec, _ = ephem(el, t, 'ztf'); miss = []
    def one(i):
        for k in range(4):
            try:
                x = get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', dict(POS=f'{ra[i]:.5f},{dec[i]:.5f}', ct='csv',
                        WHERE=f'obsjd>{t[i] - step / 2 + 2400000.5:.4f} AND obsjd<{t[i] + step / 2 + 2400000.5:.4f}'), timeout=30, tries=1).text
                return list(csv.DictReader(io.StringIO(x)))
            except Exception: time.sleep(2 * k + 1)
        miss.append(float(t[i])); return []
    out = {}
    with cf.ThreadPoolExecutor(6) as ex:
        for l in ex.map(one, range(len(t))):
            for q in l:
                if int(q['infobits']) >= 33554432: continue            # unusable by ZTF's own flag
                n = f"ztf_{q['filefracday']}_{int(q['field']):06d}_{q['filtercode']}_c{int(q['ccdid']):02d}_{q['imgtypecode']}_q{q['qid']}_sciimg"
                out[n] = dict(archive='ztf', image=n, mjd=float(q['obsjd']) - 2400000.5 + float(q['exptime']) / 172800, filt=q['filtercode'], exptime=float(q['exptime']), maglim=float(q['maglimit']))
    if miss: print(f'  IRSA gave no answer for {len(miss)} of {len(t)} time blocks', flush=True)
    r = sorted(out.values(), key=lambda q: q['mjd'])
    if r:
        for q, a, d in zip(r, *ephem(el, [q['mjd'] for q in r], 'ztf')[:2]): q.update(ra=float(a), dec=float(d))
    return r


def exposures_known(name, start, stop, step=800.):
    """Known object: osculating elements per time block, then positions from Horizons."""
    n = max(1, math.ceil((stop - start) / step)); e = np.linspace(start, stop, n + 1)
    with cf.ThreadPoolExecutor(4) as ex:
        b = ex.map(lambda q: exposures(jpl_elements(name, sum(q) / 2), *q), zip(e, e[1:]))
        rows = list({(x['archive'], x['image']): x for y in b for x in y}.values())
    if rows:
        for x, j in zip(rows, jpl_radec(name, [x['mjd'] for x in rows])): x.update(ra=float(j[0]), dec=float(j[1]), V=float(j[4]))
    return rows


# ---------- cutouts ----------
class RangeFile(io.RawIOBase):
    def __init__(self, url):
        self.url, self.pos, self.s = url, 0, requests.Session()
        r = self.s.head(url, timeout=30); r.raise_for_status(); self.n = int(r.headers['Content-Length'])
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, o, w=0):
        self.pos = o + (0, self.pos, self.n)[w]; return self.pos
    def readinto(self, b):
        if self.pos >= self.n: return 0
        r = self.s.get(self.url, headers={'Range': f'bytes={self.pos}-{min(self.n, self.pos + len(b)) - 1}'}, timeout=60)
        r.raise_for_status(); b[:len(r.content)] = r.content; self.pos += len(r.content); return len(r.content)


def cut_ztf(x, size):
    m = re.match(r'ztf_(\d{4})(\d{4})(\d{6})_', x['image'])
    url = 'https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/%s.fits' % (*m.groups(), x['image'])
    h = fits.open(io.BytesIO(get(url, dict(center=f"{x['ra']:.6f},{x['dec']:.6f}", size=f'{size}arcsec', gzip='false')).content))[0]
    return h.data.astype(float), WCS(h.header), h.header.get('MAGZP')


def cut_ps1(x, size):
    c = x['image'].split('.')
    url = f"https://stpubdata.s3.amazonaws.com/panstarrs/ps1/public/rings.v3.skycell/{c[3]}/{c[4]}/{x['image']}.fits"
    with fits.open(io.BufferedReader(RangeFile(url), 1 << 18), lazy_load_hdus=True) as f:
        h = f[1]; hd = h.header; w = WCS(hd)
        px, py = w.world_to_pixel_values(x['ra'], x['dec'])
        n = int(size / 0.25 / 2); i, j = int(round(float(py))), int(round(float(px)))
        i0, j0 = max(i - n, 0), max(j - n, 0)
        if i0 >= h.shape[0] or j0 >= h.shape[1] or i + n < 0 or j + n < 0: raise ValueError('off image')
        a = np.asarray(h.section[i0:i + n + 1, j0:j + n + 1], float)
    al = 2.5 / math.log(10)                  # warps are stored on an asinh scale
    if 'BSOFTEN' in hd: a = hd['BOFFSET'] + 2 * hd['BSOFTEN'] * np.sinh(a / al)
    w = w.deepcopy(); w.wcs.crpix -= [j0, i0]
    return a, w, 25 + 2.5 * math.log10(hd.get('EXPTIME') or x['exptime'])


def cut_skymapper(x, size):
    d = size / 3600
    p = dict(POS=f"{x['ra']:.6f},{x['dec']:.6f}", SIZE=f'{d:.5f}', FORMAT='image/fits', INTERSECT='covers', RESPONSEFORMAT='CSV',
             MJD_START=x['mjd'] - .002, MJD_END=x['mjd'] + .002)
    r = [q for q in csv.DictReader(io.StringIO(get('https://api.skymapper.nci.org.au/public/siap/dr4/query', p).text))
         if q['unique_image_id'].startswith(x['image'].split('-')[0])]
    if not r: raise ValueError('not in SkyMapper DR4 at this position')
    h = fits.open(io.BytesIO(get(r[0]['get_fits']).content))[0]
    return h.data.astype(float), WCS(h.header), None


def decam_sec(n):
    m = re.search(r'c4d_(\d{6})_(\d\d)(\d\d)(\d\d)', n)
    return m and (m.group(1), int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4)))


def cut_decam(x, size):
    try: return cut_legacy(x, size)
    except (ValueError, RuntimeError, OSError) as e:
        try: return cut_datalab(x, size)
        except (ValueError, RuntimeError, OSError) as f: raise ValueError(f'{e}; {f}')


def cut_legacy(x, size):
    """DECam exposures used by Legacy Surveys DR10 (to 2021), from its public viewer."""
    k = decam_sec(x['image'])
    if not k: raise ValueError('old raw name, no cutout route')
    s = get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f"{x['ra']:.5f}", dec=f"{x['dec']:.5f}", layer='ls-dr10')).text
    for ccd, ref in re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})', s):
        t = decam_sec(ref)
        if t[0] == k[0] and abs(t[1] - k[1]) < 5: break
    else: raise ValueError('not in Legacy Surveys DR10')
    b = get(f'https://www.legacysurvey.org/viewer/image-data/ls-dr10/{ccd}', timeout=90).content
    h = fits.open(io.BytesIO(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b))[-1]
    w = WCS(h.header); px, py = map(float, w.world_to_pixel_values(x['ra'], x['dec'])); n = int(size / 0.262 / 2)
    i0, j0 = max(int(py) - n, 0), max(int(px) - n, 0); a = h.data[i0:int(py) + n + 1, j0:int(px) + n + 1].astype(float)
    if min(a.shape) < 10: raise ValueError('target at image edge')
    w.wcs.crpix -= [j0, i0]; return a, w, None


_sia = {}
def cut_datalab(x, size):
    key = (round(x['ra'], 2), round(x['dec'], 2))
    if key not in _sia:
        s = get('https://datalab.noirlab.edu/sia/calibrated_all', dict(POS=f"{x['ra']:.6f},{x['dec']:.6f}", SIZE='0.01'), timeout=90).text
        f = re.findall(r'<FIELD[^>]*name="([^"]*)"', s)
        _sia[key] = [dict(zip(f, (v.replace('&amp;', '&') for v in re.findall(r'<TD>(.*?)</TD>', t, re.S))))
                     for t in re.findall(r'<TR>(.*?)</TR>', s, re.S)]
    k = decam_sec(x['image'])
    if not k: raise ValueError('old raw name, no cutout route')
    r = []
    for q in _sia[key]:                     # match on exposure start; reductions can differ by a second or two
        q['ref'] = (re.search(r'siaRef=([^&]*)', q.get('access_url', '')) or [0, ''])[1]; t = decam_sec(q['ref'])
        if t and t[0] == k[0] and abs(t[1] - k[1]) < 5 and re.search(r'_o[op]i_', q['ref']): r.append(q)
    r.sort(key=lambda q: '_ooi_' not in q['ref'])
    if not r: raise ValueError('not in Data Lab SIA at this position')
    d = size / 3600
    url = re.sub(r'&(POS|SIZE)=[^&]*', '', r[0]['access_url']) + f"&POS={x['ra']:.6f},{x['dec']:.6f}&SIZE={d:.5f},{d:.5f}"
    f = fits.open(io.BytesIO(get(url).content)); h = next(q for q in f if q.data is not None)
    return h.data.astype(float), WCS(h.header), h.header.get('MAGZERO') or f[0].header.get('MAGZERO')


CUT = dict(ztf=cut_ztf, ps1=cut_ps1, skymapper=cut_skymapper, decam=cut_decam)


def measure(a, w, ra, dec, zp, rad=1.5, npix_ctrl=200):
    """Aperture sum at the predicted place and its S/N from random empty-sky apertures in the same cutout."""
    sc = math.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600
    x, y = map(float, w.world_to_pixel_values(ra, dec)); R = rad / sc
    yy, xx = np.indices(a.shape)
    def ap(cx, cy):
        m = (xx - cx) ** 2 + (yy - cy) ** 2 <= R * R
        return np.nansum(a[m] - bg) if np.isfinite(a[m]).mean() > .9 else np.nan
    good = a[np.isfinite(a)]
    if good.size < 100: raise ValueError('blank cutout')
    bg = np.median(good)
    if not (R < x < a.shape[1] - R - 1 and R < y < a.shape[0] - R - 1): raise ValueError('target at image edge')
    rng = np.random.default_rng(1); f = []
    for _ in range(npix_ctrl):
        cx, cy = rng.uniform(R, a.shape[1] - R - 1), rng.uniform(R, a.shape[0] - R - 1)
        if math.hypot(cx - x, cy - y) > 3 * R: f.append(ap(cx, cy))
    f = np.array(f); f = f[np.isfinite(f)]
    med = np.median(f); sd = 1.4826 * np.median(abs(f - med)); F = ap(x, y) - med
    return dict(flux=float(F), sn=float(F / sd), mag=float(zp - 2.5 * math.log10(F)) if zp and F > 0 else None, pix=sc, x=x, y=y)


def fetch(x, size, out=None):
    x = dict(x)
    if x['archive'] not in CUT: return {**x, 'error': 'exposure list only, no cutout route'}
    try:
        a, w, zp = CUT[x['archive']](x, size)
        x.update(measure(a, w, x['ra'], x['dec'], zp))
        x['ctrl'] = []                      # same measurement 8" away, four sides
        for dx, dy in ((8, 0), (-8, 0), (0, 8), (0, -8)):
            try: x['ctrl'].append(measure(a, w, x['ra'] + dx / 3600 / math.cos(math.radians(x['dec'])), x['dec'] + dy / 3600, zp)['sn'])
            except ValueError: pass
        if out:
            p = os.path.join(out, re.sub(r'[^\w.-]', '_', x['image']) + '.npz')
            np.savez_compressed(p, a=a.astype('f4'), hdr=w.to_header_string(), xy=[x['x'], x['y']]); x['file'] = p
    except Exception as e:
        x['error'] = f'{type(e).__name__}: {e}'[:160]
    return x


def family(ra, dec, mjd, rate, pa, dists, drate=0.0, dpa=0.0):
    """Orbits for the distances given, plus the corners of the rate and angle errors."""
    if dists is None:                          # nine distances across the range that gives bound orbits
        ok = [r for r in np.geomspace(5, 80, 140) if family(ra, dec, mjd, rate, pa, [r])]
        dists = np.unique(np.interp(np.linspace(0, len(ok) - 1, 9), range(len(ok)), ok)) if ok else []
    fam = []
    for r in dists:
        for a, b in [(0, 0)] + ([(1, 0), (-1, 0), (0, 1), (0, -1)] if drate or dpa else []):
            try: fam.append((r, orbit_from_motion(ra, dec, mjd, rate + a * drate, pa + b * dpa, r)))
            except ValueError: pass            # unbound at this distance
    return fam


def search_motion(ra, dec, mjd, rate, pa, dists, days, drate=0.0, dpa=0.0):
    """Exposures near the track; each row carries its half-spread (arcsec) over the orbit family."""
    fam = family(ra, dec, mjd, rate, pa, dists, drate, dpa)
    if not fam: raise ValueError('no bound orbit fits this motion at the distances given')
    rows = {}
    nominal = [family(ra, dec, mjd, rate, pa, [r]) for r in sorted({r for r, _ in fam})]
    with cf.ThreadPoolExecutor(4) as ex:
        lists = list(ex.map(lambda f: exposures(f[0][1], mjd - days, mjd + days), [f for f in nominal if f]))
    for l in lists:
        for x in l: rows.setdefault((x['archive'], x['image']), x)
    rows = sorted(rows.values(), key=lambda x: x['mjd'])
    if rows:
        t = [x['mjd'] for x in rows]; P = np.array([ephem(el, t)[:2] for _, el in fam])
        mid = np.median(P, 0); cd = np.cos(np.radians(mid[1]))
        off = (P[:, 0] - P[:1, 0] + 180) % 360 - 180
        mid[0] = (P[0, 0] + np.median(off, 0)) % 360            # safe across RA = 0
        dr = off - np.median(off, 0)
        s = np.hypot(dr * cd, P[:, 1] - mid[1]).max(0) * 3600
        for x, a, d, q in zip(rows, mid[0], mid[1], s): x.update(ra=float(a), dec=float(d), spread=float(q))
    return rows, fam


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--name', help='JPL small-body designation, e.g. 2005 RL43')
    g.add_argument('--elements', help='JSON with epoch (MJD), a, e, i, node, peri, M in deg')
    g.add_argument('--motion', nargs=5, type=float, metavar=('RA', 'DEC', 'MJD', 'ARCSEC_PER_H', 'PA'))
    p.add_argument('--r', nargs='+', type=float, default=None, help='distances in AU; default: nine over the bound range'); p.add_argument('--days', type=float, default=30)
    p.add_argument('--drate', type=float, default=0.); p.add_argument('--dpa', type=float, default=0.)
    p.add_argument('--start', type=float, default=55000); p.add_argument('--stop', type=float, default=61400)
    p.add_argument('--archives', nargs='+', default=['ztf', 'ps1', 'decam', 'skymapper']); p.add_argument('--size', type=float, default=40, help='arcsec')
    p.add_argument('--cutouts', type=int, default=0, help='at most this many per archive'); p.add_argument('--out', default='work/archives')
    a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
    if a.motion:
        rows, fam = search_motion(*a.motion, a.r, a.days, a.drate, a.dpa)
    else:
        rows = exposures(json.loads(a.elements), a.start, a.stop) if a.elements else exposures_known(a.name, a.start, a.stop)
    rows = [x for x in rows if x['archive'] in a.archives]
    todo = []
    for k in a.archives:
        q = [x for x in rows if x['archive'] == k]; print(f'{k}: {len(q)} exposures'); todo += q[:a.cutouts]
    if todo:
        with cf.ThreadPoolExecutor(4) as ex: done = {(x['archive'], x['image']): x for x in ex.map(lambda x: fetch(x, a.size, a.out), todo)}
        rows = [done.get((x['archive'], x['image']), x) for x in rows]
    json.dump(rows, open(os.path.join(a.out, 'exposures.json'), 'w'), indent=0)
    for x in rows[:200]:
        print(x['archive'], x['image'], f"{x['mjd']:.5f} {x['filt']} {x['ra']:.5f} {x['dec']:.5f}",
              f"+-{x['spread']:.1f}\"" if 'spread' in x else '', x.get('error') or (f"S/N {x['sn']:.1f} mag {x['mag']}" if 'sn' in x else ''))


if __name__ == '__main__':
    main()
