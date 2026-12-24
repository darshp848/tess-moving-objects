"""Independent check of the TESS side: where does my ZTF-only orbit (orbit_ztf_all.json, no TESS term) fall on the TESS
detector, with my own geometry: FFI header WCS from the public bucket (untrimmed, SIP as SPOC wrote it), TESS position from
JPL Horizons (-95, barycentric), frame time = BTJD mid minus BARYCORR from the header, light time once.
Their peaks (trimmed columns: x_full = x + 44): S19 1-4 (71.9, 1900.3) at spacecraft time BTJD 1828.6332; S59 1-4 (1202.7, 1565.3) and S73 1-3
(1917.7, 1536.9) at their cube mid-times, which are not stored: for these the distance of the peak from the predicted path is given."""
import json, re, time, io, numpy as np, requests, warnings, eph
from astropy.io import fits
from astropy.wcs import WCS
warnings.simplefilter('ignore')
S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'; B = 'https://stpubdata.s3.amazonaws.com/'
import sys
OJ = sys.argv[1] if len(sys.argv) > 1 else 'orbit_theirs.json'; J = json.load(open(OJ)); O = eph.Orbit(J.get('state', J.get('barycentric_icrf_state_au_auday')), J['epoch_jd_tdb'], 2458700, 2460400)
def get(url, **k):
    for i in range(5):
        try:
            r = S.get(url, timeout=(10, 90), **k)
            if r.status_code in (200, 206): return r
        except requests.RequestException: pass
        time.sleep(3)
    raise RuntimeError(url)
def frames(sec, yr, doy, cam, ccd):
    t = get(B, params={'list-type': 2, 'prefix': f'tess/public/ffi/s{sec:04}/{yr}/{doy:03}/{cam}-{ccd}/'}).text; return sorted(k for k in re.findall(r'<Key>([^<]+ffic\.fits)</Key>', t))
def header(key):
    raw = get(B + key, headers={'Range': 'bytes=0-287999'}).content; i = raw.find(b'XTENSION'); return fits.Header.fromstring(raw[:i].decode('ascii', 'replace')), fits.Header.fromstring(raw[i:].decode('ascii', 'replace'))
def tess(jd0, jd1):
    q = dict(format='text', COMMAND="'-95'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'", START_TIME=f"'JD{jd0}'", STOP_TIME=f"'JD{jd1}'", STEP_SIZE="'2h'", VEC_TABLE="'1'", CSV_FORMAT="'YES'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'")
    t = get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q).text; a = np.array([[float(c) for c in (l.split(',')[0], *l.split(',')[2:5])] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')])
    from scipy.interpolate import CubicSpline; return CubicSpline(a[:, 0], a[:, 1:])
out = {}
for sec, cam, ccd, days, peak, tsc in ((19, 1, 2, [(2019, d) for d in (333, 339, 345, 351, 356)], (848.312, 803.179), 1828.6201), (59, 1, 1, [(2022, d) for d in (332, 338, 344, 350, 356)], (621.7, 2007.0), None), (73, 1, 4, [(2023, 343), (2023, 349), (2023, 355), (2023, 361), (2024, 2)], (417.7, 1790.3), None)):
    rows = []; T = None
    for yr, doy in days:
        try: K = frames(sec, yr, doy, cam, ccd)
        except RuntimeError: K = []
        if not K: continue
        h0, h1 = header(K[len(K) // 2])
        if 'CRVAL1' not in h1 or 'SIP' not in str(h1.get('CTYPE1')): continue
        bt = (h1['TSTART'] + h1['TSTOP']) / 2; bc = h1.get('BARYCORR', np.nan); ts = bt - bc; w = WCS(h1)
        if T is None: T = tess(2457000 + bt - 16, 2457000 + bt + 26)
        ob = T(2457000 + ts)[None]; ra, de, rho = O.seen(np.array([2457000 + ts]), ob); x, y = w.all_world2pix(ra, de, 0); xb, yb = w.all_world2pix(*O.seen(np.array([2457000 + bt]), T(2457000 + bt)[None])[:2], 0)
        u = np.array([np.cos(np.radians(de[0])) * np.cos(np.radians(ra[0])), np.cos(np.radians(de[0])) * np.sin(np.radians(ra[0])), np.sin(np.radians(de[0]))])
        rows.append(dict(key=K[len(K) // 2].split('/')[-1], btjd_mid=bt, barycorr_d=bc, barycorr_s=bc * 86400, my_roemer_s=float(ob[0] @ u / eph.C * 86400), ts=ts, x=float(x[0]) - 44, y=float(y[0]), shift_px_if_btjd_used=float(np.hypot(xb[0] - x[0], yb[0] - y[0])), dquality=h1.get('DQUALITY'), timesys=h1.get('TIMESYS'), timeref=h1.get('TIMEREF')))
        print(sec, rows[-1], flush=True)
    if len(rows) < 2: out[sec] = dict(error='no frames'); continue
    t = np.array([r['ts'] for r in rows]); X = np.array([r['x'] for r in rows]); Y = np.array([r['y'] for r in rows]); px = np.polyfit(t, X, min(3, len(t) - 1)); py = np.polyfit(t, Y, min(3, len(t) - 1))
    tt = np.linspace(t.min() - 3, t.max() + 3, 20001); d = np.hypot(np.polyval(px, tt) - peak[0], np.polyval(py, tt) - peak[1]); j = d.argmin(); res = dict(frames=rows, peak=peak, closest_px=float(d[j]), closest_time_btjd_sc=float(tt[j]), sector_first_last_mid=[float(t.min()), float(t.max())])
    if tsc is not None: res['at_their_time'] = dict(t=tsc, x=float(np.polyval(px, tsc)), y=float(np.polyval(py, tsc)), dx=float(np.polyval(px, tsc) - peak[0]), dy=float(np.polyval(py, tsc) - peak[1]))
    v = np.hypot(np.polyval(np.polyder(px), tt[j]), np.polyval(np.polyder(py), tt[j])); res['speed_px_day'] = float(v); out[sec] = res
    print('SECTOR', sec, {k: v for k, v in res.items() if k != 'frames'}, flush=True)
json.dump(out, open('t3_tess_' + OJ.replace('.json', '') + '.json', 'w'), indent=1)
