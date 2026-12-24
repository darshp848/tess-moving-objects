"""Added test (coordinator's request): are p1 and p2 objects of Han et al. 2026 (arXiv 2611.18452)?
My ground-only orbits carried with my own n-body code to JD 2460000.5 TDB, barycentric elements (the paper's frame, per NOTE-FOR-G.md),
with errors from my covariance; distance from the Sun at the paper's sectors; and whether the object then lies on camera 1 CCD 3
(SPOC WCS of one frame of Sectors 67, 94, 105, header by HTTP Range). Paper numbers: LITERATURE.md (Tables 1 to 3) and NOTE-FOR-G.md."""
import sys, os, re, json, requests, numpy as np, warnings
from astropy.time import Time
from astropy.wcs import WCS
from astropy.coordinates import get_body_barycentric
import astropy.units as u
warnings.simplefilter('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HERE)
import orbit, tess_check as tc
TE = 2460000.5; MU = orbit.K2 * sum(orbit.BOD.values())
def bary_elements(x, t0):
    pos = orbit.propagate(x, t0, np.array([TE - 1, TE + 1])); h = 0.05
    r = pos(np.array([TE]))[0]; v = (pos(np.array([TE + h]))[0] - pos(np.array([TE - h]))[0]) / (2 * h)
    eps = np.radians(23.4392911); Rm = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]]); r, v = Rm @ r, Rm @ v
    rn = np.linalg.norm(r); hh = np.cross(r, v); ev = np.cross(v, hh) / MU - r / rn; a = 1 / (2 / rn - v @ v / MU); e = np.linalg.norm(ev)
    return np.array([a, e, np.degrees(np.arccos(hh[2] / np.linalg.norm(hh))), a * (1 - e), np.degrees(np.arctan2(hh[0], -hh[1])) % 360])
def helio_r(x, t0, dates):
    jd = np.array([Time(d, scale='tdb').jd for d in dates]); p = orbit.propagate(x, t0, jd)(jd)
    s = get_body_barycentric('sun', Time(jd, format='jd', scale='tdb')).xyz.to_value(u.au).T
    return np.linalg.norm(p - s, axis=1)
def sector_frame(sec, cam_ccd='1-3'):
    """one frame near the middle of the sector for this camera and CCD: (key, header)"""
    def pre(p):
        t = requests.get(tc.B, params={'list-type': '2', 'prefix': p, 'delimiter': '/'}, headers=tc.UA, timeout=60).text
        return re.findall(r'<Prefix>([^<]*)</Prefix>', t)[1:]
    days = [d for y in pre(f'tess/public/ffi/s{sec:04d}/') for d in pre(y)]
    d = days[len(days) // 2]
    t = requests.get(tc.B, params={'list-type': '2', 'prefix': d + cam_ccd + '/', 'max-keys': '5'}, headers=tc.UA, timeout=60).text
    k = [k for k in re.findall(r'<Key>([^<]*)</Key>', t) if k.endswith('ffic.fits')][0]
    return k, tc.header(k)[1], (days[0], days[-1])
if __name__ == '__main__':
    HAN = {'p2': dict(name='TNO-9', a='39.22(7)', e='0.2394(27)', i='16.702(3)', q='29.83(5)', r=31.2, V=21.7, H=6.7, sectors={67: '1-3', 94: '1-3'}),
           'p1': dict(name='Candidate-1', a='64 (+53 -14)', e='0.54 +- 0.22', i='18.6', q='29 +- 4', r=34.6, V=21.9, H=6.4, sectors={94: '1-3', 105: '1-3'})}
    frames = {}
    for sec in (67, 94, 105):
        try:
            k, h, span = sector_frame(sec); frames[sec] = (k, h, span); print('sector', sec, k, 'days', span, flush=True)
        except Exception as e: print('sector', sec, 'frame not reached:', str(e)[:100])
    out = {}
    for obj in ('p2', 'p1'):
        O = json.load(open(HERE + f'my_orbit_{obj}.json')); x = np.array(O['state']); cov = np.array(O['cov']); t0 = O['epoch_jd_tdb']
        el = bary_elements(x, t0); sc = np.array([1e-4] * 3 + [1e-8] * 3) * 10; J = np.zeros((5, 6))
        for k in range(6):
            d = np.zeros(6); d[k] = sc[k]; J[:, k] = (bary_elements(x + d, t0) - el) / sc[k]
        err = np.sqrt(np.diag(J @ cov @ J.T))
        rec = dict(paper=HAN[obj], mine_barycentric_JD2460000p5=dict(a=el[0], e=el[1], i=el[2], q=el[3], node=el[4]), mine_1sigma=dict(a=err[0], e=err[1], i=err[2], q=err[3], node=err[4]), sectors={})
        print(obj, HAN[obj]['name'], 'mine: a %.3f+-%.3f e %.4f+-%.4f i %.3f+-%.3f q %.2f+-%.2f' % (el[0], err[0], el[1], err[1], el[2], err[2], el[3], err[3]), '| paper:', {k: HAN[obj][k] for k in 'aeiq'})
        for sec, cc in HAN[obj]['sectors'].items():
            if sec not in frames: continue
            k, h, span = frames[sec]; tm = (h['TSTART'] + h['TSTOP']) / 2 + 2457000.0; w = WCS(h)
            ra, de, r = orbit.predict(np.array([tm]), x0=x, t0=t0, geocentric=True)     # seen from the Earth's centre: TESS is within 0.003 au, under 1 px at 30 au
            col, row = w.all_world2pix([[ra[0], de[0]]], 0)[0]; rh = helio_r(x, t0, [Time(tm, format='jd').isot])[0]
            on = bool(44 <= col < 2092 and 0 <= row < 2048)
            rec['sectors'][sec] = dict(frame=k, jd=tm, date=Time(tm, format='jd').isot[:10], ra=float(ra[0]), dec=float(de[0]), trimmed_x=float(col - 44), y=float(row), on_cam1_ccd3=on, paper_ccd=cc, r_helio_au=float(rh))
            print('   sector %d (%s): RA %.3f Dec %.3f -> x %.0f y %.0f on camera 1 CCD 3: %s (paper: %s); distance from the Sun %.2f au (paper r %.1f)' % (sec, Time(tm, format='jd').isot[:10], ra[0], de[0], col - 44, row, on, cc, rh, HAN[obj]['r']), flush=True)
        out[obj] = rec
    json.dump(out, open(HERE + 'han_check.json', 'w'), indent=1)
