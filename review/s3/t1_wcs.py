"""Test 1, pixel-to-sky step. SPOC WCS (with SIP) of one mid-sector FFI per sector, header read by HTTP Range from the public bucket.
Project pixels are trimmed and 0-based: full-frame 0-based column = x + 44, row = y."""
import requests, re, json, numpy as np, warnings
from astropy.io import fits
from astropy.wcs import WCS
warnings.simplefilter('ignore')
UA = {'User-Agent': 'research-client/1.0'}; B = 'https://stpubdata.s3.amazonaws.com/'
def keys(prefix):
    t = requests.get(B, params={'list-type': '2', 'prefix': prefix, 'max-keys': '1000'}, headers=UA, timeout=60).text
    return [k for k in re.findall(r'<Key>([^<]*)</Key>', t) if k.endswith('ffic.fits')]
def header(key):
    r = requests.get(B + key, headers=dict(UA, Range='bytes=0-34559'), timeout=90); assert r.status_code == 206, r.status_code
    raw = r.content; cards = [raw[i:i + 80].decode('ascii', 'replace') for i in range(0, len(raw), 80)]
    ends = [i for i, c in enumerate(cards) if c.strip() == 'END']; h0 = fits.Header.fromstring(''.join(cards[:ends[0] + 1]))
    start = ((ends[0] + 1 + 35) // 36) * 36; h1 = fits.Header.fromstring(''.join(cards[start:ends[1] + 1])); return h0, h1
out = {}
for sec, pref, want_jd, x, y in ((3, 'tess/public/ffi/s0003/2018/277/1-3/', 2458395.72, 373.7, 1776.3), (30, 'tess/public/ffi/s0030/2020/280/1-3/', 2459129.22, 48.2, 1740.5)):
    ks = keys(pref); best = None
    for k in ks[::max(1, len(ks) // 12)] + ks:      # coarse then all would be many requests: use file-name time instead
        break
    def name_jd(k):
        m = re.search(r'tess(\d{4})(\d{3})(\d{2})(\d{2})(\d{2})', k); from astropy.time import Time
        return Time(f'{m[1]}:{m[2]}:{m[3]}:{m[4]}:{m[5]}', format='yday', scale='utc').jd
    k = min(ks, key=lambda k: abs(name_jd(k) - want_jd)); h0, h1 = header(k); w = WCS(h1)
    tmid_btjd = (h1['TSTART'] + h1['TSTOP']) / 2; bary = h1.get('BARYCORR'); jd_tdb_bary = tmid_btjd + 2457000.0; jd_tdb_sc = jd_tdb_bary - (bary or 0)
    col0 = x + 44.0; row0 = y                      # 0-based full-frame pixel
    ra, dec = w.all_pix2world([[col0, row0]], 0)[0]
    ra_lin, dec_lin = w.wcs_pix2world([[col0, row0]], 0)[0]
    # local scale and axes: sky offsets for +1 px in x and y
    c = np.cos(np.radians(dec)); J = []
    for dx, dy in ((1, 0), (0, 1)):
        r2, d2 = w.all_pix2world([[col0 + dx, row0 + dy]], 0)[0]; J.append([(r2 - ra) * c * 3600, (d2 - dec) * 3600])
    J = np.array(J).T     # columns: sky change (E, N arcsec) per px in x, y
    out[sec] = dict(file=k, tstart_btjd=h1['TSTART'], tstop_btjd=h1['TSTOP'], barycorr_d=bary, jd_tdb_bary_mid=jd_tdb_bary, jd_tdb_spacecraft_mid=jd_tdb_sc,
                    pixel_trimmed=[x, y], pixel_full_0based=[col0, row0], ra=float(ra), dec=float(dec), ra_no_sip=float(ra_lin), dec_no_sip=float(dec_lin),
                    jac_EN_per_px=J.tolist(), px_scale_arcsec=[float(np.hypot(*J[:, 0])), float(np.hypot(*J[:, 1]))], ra_nom=h1.get('RA_NOM'), crval=[h1['CRVAL1'], h1['CRVAL2']], a_order=h1.get('A_ORDER'))
    print(sec, json.dumps(out[sec], indent=1))
json.dump(out, open('/home/user/tess-moving-objects/review/s3/t1_wcs.json', 'w'), indent=1)
