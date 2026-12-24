"""Step 3: carry the ground-only orbit (my_orbit.json) to TESS Sector 7, camera 1 CCD 4, and compare with the peak.
TESS position: JPL Horizons vectors, body -95 relative to the solar system barycentre (500@0), TDB.
Pixels: SPOC WCS (TAN-SIP) of five calibrated FFIs spread over the sector, header read by HTTP Range from the public bucket.
Each frame's own WCS is used at that frame's time, so the change of aberration over the sector is in the WCS.
Spacecraft time = BTJD - BARYCORR (header). Search pixels: x = FITS column - 1 - 44, y = FITS row - 1."""
import sys, os, re, json, urllib.parse, numpy as np, requests, warnings
from astropy.io import fits
from astropy.wcs import WCS
warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import orbit
B = 'https://stpubdata.s3.amazonaws.com/'; UA = {'User-Agent': 'astro-research-client/1.0'}
PEAK = dict(x=783.7749700397487, y=1741.8012393801212, vx=3.3403381569222725, vy=0.24194109753487306, tref=1503.892670301186)   # worker E, results/part-c/s0007_1_4_slow.json
OTHER = dict(x=335.8484063895961, y=1813.356129692132, vx=3.51503571982797, vy=0.19275181034237554)

def frame(day):
    p = f'tess/public/ffi/s0007/2019/{day:03d}/1-4/'
    t = requests.get(B + '?list-type=2&prefix=' + urllib.parse.quote(p), headers=UA, timeout=60).text
    k = [x for x in re.findall(r'<Key>([^<]+)</Key>', t) if x.endswith('ffic.fits')]
    key = k[len(k) // 2]
    raw = requests.get(B + key, headers={**UA, 'Range': 'bytes=0-46079'}, timeout=60).content
    h0 = fits.Header.fromstring(raw[:2880 * 4].decode('latin1')) if False else None
    s = raw.decode('latin1'); i = s.index('XTENSION'); hdr = fits.Header.fromstring(s[i:i + 2880 * 8])
    return key.split('/')[-1], hdr

def horizons_tess(jd_tdb):
    q = {'format': 'json', 'COMMAND': "'-95'", 'CENTER': "'500@0'", 'EPHEM_TYPE': "'VECTORS'", 'REF_PLANE': "'FRAME'", 'OUT_UNITS': "'AU-D'", 'VEC_TABLE': "'2'", 'CSV_FORMAT': "'YES'", 'OBJ_DATA': "'NO'",
         'TIME_TYPE': "'TDB'", 'TLIST': "'" + ','.join('%.7f' % j for j in jd_tdb) + "'"}
    r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, headers=UA, timeout=90).json()['result']
    rows = [l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
    return np.array([[float(v) for v in l[2:5]] for l in rows])

def track(x, t0, frames):
    """pixel place of the orbit at each frame's time, with that frame's WCS"""
    out = []
    bt = np.array([0.5 * (h['TSTART'] + h['TSTOP']) for _, h in frames]); bc = np.array([h['BARYCORR'] for _, h in frames])
    jd = bt + 2457000.0 - bc                      # TDB at the spacecraft
    T = horizons_tess(jd); pos = orbit.propagate(x, t0, jd)
    for k, (name, h) in enumerate(frames):
        lt = 0.0
        for _ in range(4): d = pos(np.array([jd[k] - lt]))[0] - T[k]; r = np.linalg.norm(d); lt = r / orbit.C_AUD
        ra = np.degrees(np.arctan2(d[1], d[0])) % 360; de = np.degrees(np.arcsin(d[2] / r))
        w = WCS(h); c, rr = w.all_world2pix(ra, de, 1)
        out.append(dict(frame=name, btjd=float(bt[k]), barycorr=float(bc[k]), ra=float(ra), dec=float(de), dist_au=float(r), x=float(c) - 1 - 44, y=float(rr) - 1))
    return out

if __name__ == '__main__':
    my = json.load(open(HERE + 'my_orbit.json')); x = np.array(my['state']); t0 = my['epoch_jd_tdb']; C = np.array(my['cov'])
    frames = [frame(d) for d in (9, 13, 17, 21, 24, 28, 31)]
    for n, h in frames: print(n, 'BTJD mid %.4f' % (0.5 * (h['TSTART'] + h['TSTOP'])), 'BARYCORR %.6f d' % h['BARYCORR'])
    tr = track(x, t0, frames); bt = np.array([q['btjd'] for q in tr]); X = np.array([q['x'] for q in tr]); Y = np.array([q['y'] for q in tr])
    px = np.polyfit(bt - PEAK['tref'], X, 2); py = np.polyfit(bt - PEAK['tref'], Y, 2)
    mx = np.polyfit(bt - PEAK['tref'], X, 1); my_ = np.polyfit(bt - PEAK['tref'], Y, 1)
    at = np.array([np.polyval(px, 0), np.polyval(py, 0)]); rate = np.array([mx[0], my_[0]])
    # error of the place from the orbit covariance (finite differences)
    J = np.zeros((2, 6)); sc = np.array([1e-4] * 3 + [1e-8] * 3)
    for i in range(6):
        dx = np.zeros(6); dx[i] = sc[i]; a = track(x + dx, t0, frames[3:4])[0]; b = track(x - dx, t0, frames[3:4])[0]
        J[:, i] = [(a['x'] - b['x']) / (2 * sc[i]), (a['y'] - b['y']) / (2 * sc[i])]
    P = J @ C @ J.T; sig = np.sqrt(np.diag(P))
    for q in tr: print('  BTJD %.3f  RA %.5f Dec %+.5f  dist %.3f au  x %.2f y %.2f' % (q['btjd'], q['ra'], q['dec'], q['dist_au'], q['x'], q['y']))
    res = dict(peak=PEAK, orbit_place_at_tref=at.tolist(), orbit_mean_rate_px_per_day=rate.tolist(), orbit_place_sigma_px=sig.tolist(),
               place_minus_peak_px=(at - [PEAK['x'], PEAK['y']]).tolist(), rate_minus_peak=(rate - [PEAK['vx'], PEAK['vy']]).tolist(),
               dist_from_peak_px=float(np.hypot(*(at - [PEAK['x'], PEAK['y']]))), dist_from_other_peak_px=float(np.hypot(*(at - [OTHER['x'], OTHER['y']]))),
               rate_minus_other_peak=(rate - [OTHER['vx'], OTHER['vy']]).tolist(), track=tr)
    print('\norbit at tref %.4f: x %.2f y %.2f (1-sigma from the orbit %.2f %.2f px); mean rate %.3f %.3f px/day' % (PEAK['tref'], at[0], at[1], sig[0], sig[1], rate[0], rate[1]))
    print('peak (783.8, 1741.8), rate %.3f %.3f: place difference %+.2f %+.2f px (%.2f px), rate difference %+.3f %+.3f px/day' % (PEAK['vx'], PEAK['vy'], *res['place_minus_peak_px'], res['dist_from_peak_px'], *res['rate_minus_peak']))
    print('other peak (335.9, 1813.4): %.1f px away; rate difference %+.3f %+.3f px/day' % (res['dist_from_other_peak_px'], *res['rate_minus_other_peak']))
    json.dump(res, open(HERE + 'tess_check.json', 'w'), indent=1)
