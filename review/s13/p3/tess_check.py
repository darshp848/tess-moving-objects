"""Step 3: is the ground object the TESS peak? My ground-only orbit (my_orbit_<obj>.json) propagated with my own n-body code to
Sector 13 times, seen from TESS (JPL Horizons vectors of -95 about the solar system barycentre), converted to pixels with the SPOC
WCS (with SIP) of the FFI nearest each time (header by HTTP Range). Project pixels: trimmed, 0-based: x = full-frame column - 44, y = row.
Peak place, rate and reference time from worker E's field file (origin/survey-e results/part-c/s0013_1_3_slow.json)."""
import sys, os, re, json, requests, numpy as np, warnings
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
warnings.simplefilter('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE + '..')   # copy of ../tess_check.py with the p3 peak
import orbit
UA = {'User-Agent': 'astro-research-client/1.0'}; B = 'https://stpubdata.s3.amazonaws.com/'
TREF = 1668.9291472701757; SPAN = (1655.4537640381575, 1682.349841564904)     # BTJD, from E's files
PEAKS = {'p3': dict(x=1527.8158, y=1959.2888, vx=4.5917, vy=0.3725), 'p1': dict(x=868.5013, y=1928.2256, vx=4.0616, vy=0.1520), 'p2': dict(x=994.6984, y=1995.2980, vx=4.4835, vy=-0.0309)}

def keys():
    out = []; tok = None
    while True:
        p = {'list-type': '2', 'prefix': 'tess/public/ffi/s0013/', 'max-keys': '1000'}
        if tok: p['continuation-token'] = tok
        t = requests.get(B, params=p, headers=UA, timeout=60).text
        out += [k for k in re.findall(r'<Key>([^<]*)</Key>', t) if '-1-3-' in k and k.endswith('ffic.fits')]
        m = re.search(r'<NextContinuationToken>([^<]*)<', t)
        if not m: break
        tok = m[1]
    return out
def name_jd(k):
    m = re.search(r'tess(\d{4})(\d{3})(\d{2})(\d{2})(\d{2})', k)
    return Time(f'{m[1]}:{m[2]}:{m[3]}:{m[4]}:{m[5]}', format='yday', scale='utc').jd
def header(key):
    r = requests.get(B + key, headers=dict(UA, Range='bytes=0-34559'), timeout=90); assert r.status_code == 206, r.status_code
    raw = r.content; cards = [raw[i:i + 80].decode('ascii', 'replace') for i in range(0, len(raw), 80)]
    ends = [i for i, c in enumerate(cards) if c.strip() == 'END']; h0 = fits.Header.fromstring(''.join(cards[:ends[0] + 1]))
    start = ((ends[0] + 1 + 35) // 36) * 36; return h0, fits.Header.fromstring(''.join(cards[start:ends[1] + 1]))
def tess_bary(jd_tdb):
    """TESS position about the solar system barycentre, ICRF, au (JPL Horizons vectors)"""
    q = dict(format='text', COMMAND="'-95'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='VECTORS', CENTER="'500@0'", REF_PLANE='FRAME', OUT_UNITS='AU-D', VEC_TABLE='1',
             TLIST="'" + ' '.join('%.8f' % t for t in jd_tdb) + "'", TIME_TYPE='TDB')
    t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, headers=UA, timeout=90).text
    blk = t[t.index('$$SOE'):t.index('$$EOE')]
    v = re.findall(r'X\s*=\s*(\S+)\s+Y\s*=\s*(\S+)\s+Z\s*=\s*(\S+)', blk)
    jds = np.array(re.findall(r'^(\d{7}\.\d+) = A\.D\.', blk, re.M), float)
    assert len(v) == len(jd_tdb) == len(jds), t[:1500]
    v = np.array(v, float); out = np.empty((len(jd_tdb), 3))
    for i, tt in enumerate(jd_tdb):     # Horizons returns the list sorted by time: match each row by its printed JD
        k = np.argmin(abs(jds - tt)); assert abs(jds[k] - tt) < 2e-8, (jds[k], tt); out[i] = v[k]
    return out

if __name__ == '__main__':
    ks = keys(); print(len(ks), 'camera 1 CCD 3 frames listed', flush=True)
    res = {}; H = {}
    for lab, bt in (('start', SPAN[0]), ('mid', TREF), ('end', SPAN[1])):
        k = min(ks, key=lambda k: abs(name_jd(k) + 0.0104 - (bt + 2457000)))    # file name = start of the 30 min frame (UTC)
        h0, h1 = header(k); bary = float(h1['BARYCORR']); H[lab] = dict(file=k, tstart=h1['TSTART'], tstop=h1['TSTOP'], barycorr_d=bary, w=WCS(h1), bt=bt)
        print(lab, k, 'TSTART %.5f TSTOP %.5f BARYCORR %.6f d' % (h1['TSTART'], h1['TSTOP'], bary), flush=True)
    jd_sc = np.array([H[l]['bt'] + 2457000.0 - H[l]['barycorr_d'] for l in ('start', 'mid', 'end')])
    jd_sc = np.concatenate([jd_sc, [jd_sc[1] - 1.0, jd_sc[1] + 1.0]])
    tb = tess_bary(jd_sc)
    for obj in ['p3']:
        O = json.load(open(HERE + f'my_orbit_{obj}.json')); x0 = np.array(O['state']); cov = np.array(O['cov']); t0 = O['epoch_jd_tdb']
        def pix(x):
            pos = orbit.propagate(x, t0, jd_sc); lt = np.zeros(len(jd_sc))
            for _ in range(4):
                d = pos(jd_sc - lt) - tb; r = np.linalg.norm(d, axis=1); lt = r / orbit.C_AUD
            ra = np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360; de = np.degrees(np.arcsin(d[:, 2] / r))
            out = []
            for i, l in enumerate(('start', 'mid', 'end', 'mid', 'mid')):
                c, rw = H[l]['w'].all_world2pix([[ra[i], de[i]]], 0)[0]; out.append([c - 44.0, rw])
            return np.array(out), ra, de, r
        P, ra, de, r = pix(x0)
        def summary(P):
            return np.array([P[1, 0], P[1, 1], (P[4, 0] - P[3, 0]) / 2, (P[4, 1] - P[3, 1]) / 2, (P[2, 0] - P[0, 0]) / (SPAN[1] - SPAN[0]), (P[2, 1] - P[0, 1]) / (SPAN[1] - SPAN[0])])
        s0 = summary(P); J = np.zeros((6, 6)); sc = np.array([1e-4] * 3 + [1e-8] * 3) * 10
        for k in range(6):
            d = np.zeros(6); d[k] = sc[k]; J[:, k] = (summary(pix(x0 + d)[0]) - s0) / sc[k]
        es = np.sqrt(np.diag(J @ cov @ J.T)); pk = PEAKS[obj]
        dx, dy = s0[0] - pk['x'], s0[1] - pk['y']
        res[obj] = dict(peak=pk, tref_btjd=TREF, jd_tdb_spacecraft_mid=float(jd_sc[1]), frames={l: {k: v for k, v in H[l].items() if k != 'w'} for l in H},
                        sky_from_tess_mid=[float(ra[1]), float(de[1])], dist_from_tess_au=float(r[1]),
                        pred_xy_mid=[float(s0[0]), float(s0[1])], pred_xy_err_from_orbit=[float(es[0]), float(es[1])],
                        pred_rate_inst_px_day=[float(s0[2]), float(s0[3])], pred_rate_mean_over_sector_px_day=[float(s0[4]), float(s0[5])], pred_rate_err=[float(es[4]), float(es[5])],
                        pred_xy_start_end=[P[0].tolist(), P[2].tolist()],
                        minus_peak_px=[float(dx), float(dy)], dist_px=float(np.hypot(dx, dy)),
                        rate_minus_peak_inst=[float(s0[2] - pk['vx']), float(s0[3] - pk['vy'])], rate_minus_peak_mean=[float(s0[4] - pk['vx']), float(s0[5] - pk['vy'])])
        res[obj]['pass_place_1px'] = bool(np.hypot(dx, dy) <= 1.0)
        res[obj]['pass_rate_0p3'] = bool(max(abs(s0[4] - pk['vx']), abs(s0[5] - pk['vy'])) <= 0.3)
        print(obj, json.dumps(res[obj], indent=1), flush=True)
    old = json.load(open(HERE + 'tess_check.json')) if os.path.exists(HERE + 'tess_check.json') else {}
    old.update(res); json.dump(old, open(HERE + 'tess_check.json', 'w'), indent=1)
