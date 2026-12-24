"""G3 (bright bodies, row and readout index) and G4 (reflection through the camera centre). usage: g34.py NAME [plant]"""
from common import *
import itertools
from astropy.coordinates import SkyCoord
from astropy.time import Time
name = sys.argv[1]
if name == 'A8_S44': from s44 import P44; P = P44()
else: P = Path_(name)
sec, own = P.sec, P.ccd; W = {c: wcs(sec, c) for c in (1, 2, 3, 4)}
corn = {c: W[c].all_pix2world([[0, 0], [2047, 0], [0, 2047], [2047, 2047]], 0) for c in W}; best = None
for combo in itertools.product(range(4), repeat=4):
    pts = SkyCoord([corn[c + 1][k][0] for c, k in enumerate(combo)], [corn[c + 1][k][1] for c, k in enumerate(combo)], unit='deg'); v = pts.cartesian.xyz.value.mean(1)
    m = SkyCoord(ra=np.degrees(np.arctan2(v[1], v[0])) % 360, dec=np.degrees(np.arctan2(v[2], np.hypot(v[0], v[1]))), unit='deg'); sp = pts.separation(m).max().deg
    if best is None or sp < best[0]: best = (sp, m, combo)
cam = best[1]; print(name, 'camera centre', round(cam.ra.deg, 3), round(cam.dec.deg, 3), 'corner spread', round(best[0], 3), 'corners', best[2], flush=True)
def gnom(ra, de):
    a, d = np.radians(ra), np.radians(de); a0, d0 = cam.ra.rad, cam.dec.rad; c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    return np.degrees(np.cos(d) * np.sin(a - a0) / c), np.degrees((np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c), c
def hor(cmd, step='1h'):
    f = D / f"hor_{sec}_{re.sub('[^A-Za-z0-9]', '_', cmd)}.npy"
    if f.exists(): return np.load(f)
    p = dict(format='text', COMMAND=f"'{cmd}'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'500@-95'", START_TIME=f"'JD{2457000+P.tref-P.half:.4f}'", STOP_TIME=f"'JD{2457000+P.tref+P.half:.4f}'", STEP_SIZE=f"'{step}'", QUANTITIES="'1,9,20'", CSV_FORMAT='YES', ANG_FORMAT='DEG', CAL_FORMAT='JD', EXTRA_PREC='YES')
    for i in range(5):
        try:
            tx = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=p, headers=UA, timeout=120).text
            if '$$SOE' in tx: break
        except Exception as e: tx = repr(e)
        time.sleep(3 * (i + 1))
    if '$$SOE' not in tx: print('Horizons failed', cmd, tx[-200:].replace('\n', ' ')); return None
    def g(v):
        try: return float(v)
        except ValueError: return np.nan
    R = np.array([[g(l[0]) - 2457000, g(l[3]), g(l[4]), g(l[5]), g(l[7])] for l in (x.split(',') for x in tx.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines())]); np.save(f, R); return R
hms = lambda v: f"{int(v%360/15):02d}-{int(v%360/15%1*60):02d}-{int(v%360/15*60%1*60):02d}"
dms = lambda v: ('M' if v < 0 else '') + f"{int(abs(v)):02d}-{int(abs(v)%1*60):02d}-{int(abs(v)*60%1*60):02d}"
fs = D / f'sb_{sec}.json'; notcov = []
if fs.exists(): sb, notcov = json.loads(fs.read_text())
else:
    sb = {}; half = 12 * np.sqrt(2) + 3
    def ask(a):
        k, dt = a; tt = Time(P.tref + dt + 2457000, format='jd', scale='tdb').utc.strftime('%Y-%m-%d_%H:%M:%S'); rh = min(half / np.cos(cam.dec.rad), 179.)
        p = {'sb-kind': k, 'mpc-code': '500', 'obs-time': tt, 'fov-ra-lim': hms(cam.ra.deg - rh) + ',' + hms(cam.ra.deg + rh), 'fov-dec-lim': dms(max(cam.dec.deg - half, -89.9)) + ',' + dms(min(cam.dec.deg + half, 89.9)), 'mag-required': 'true', 'vmag-lim': '13.5', 'two-pass': 'true'}
        for i in range(5):
            try:
                r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=p, headers=UA, timeout=400); j = r.json()
                if 'n_first_pass' in j or 'n_second_pass' in j or 'signature' in j and r.status_code == 200: return a, j.get('data_second_pass', j.get('data_first_pass', []))
                e = r.text[:200]
            except Exception as x: e = repr(x)[:200]
            time.sleep(5 * (i + 1))
        print('sb_ident failed', a, e, flush=True); return a, None
    for a in [(k, dt) for k in 'ac' for dt in (-P.half, 0., P.half)]:          # one request at a time (rule of the service)
        a, R = ask(a)
        if R is None: notcov.append(f'sb_ident {a}'); continue
        print('sb_ident', a, len(R), flush=True)
        for r in R: sb[r[0].strip()] = a[0]
    fs.write_text(json.dumps([sb, notcov]))
bod = [(n, c) for n, c in dict(Mercury='199', Venus='299', Moon='301', Earth='399', Mars='499', Jupiter='599', Saturn='699', Uranus='799', Neptune='899').items()]
for n, k in sb.items():
    m = re.match(r'^(\d+) ', n); des = re.search(r'\(([^)]+)\)\s*$', n)
    if k == 'c': c = 'DES=' + (n.split('/')[0] if re.match(r'^\d+[PDI]/', n) else (des[1] if des and re.search(r'\d', des[1]) else re.sub(r'\s*\(.*', '', n))) + ';CAP;NOFRAG'
    else: c = m[1] + ';' if m else 'DES=' + (des[1] if des else n) + ';'
    bod.append((n, c))
with ThreadPoolExecutor(3) as p: E = list(p.map(lambda b: hor(b[1]), bod))
def judge(path, bodies=None, own_=own):
    """path: function BTJD -> x, y (trimmed) of the peak on its CCD"""
    res = []
    for (n, c), e in zip(bod, E):
        if e is None: res.append(dict(name=n, error='not covered')); continue
        t = e[:, 0]; q = path(t); on = (q > -.5).all(1) & (q < 2047.5).all(1); ok = np.abs(q).max(1) < 1e4
        ra, de = W[own_].all_pix2world(q, 0).T; px, py, _ = gnom(ra, de); xi, eta, cc = gnom(e[:, 1], e[:, 2]); rad = np.where(cc > 0, np.hypot(xi, eta), 180.)
        r = dict(name=n, V=round(float(np.nanmin(e[:, 3])), 1), cam_radius_deg=[round(float(rad.min()), 1), round(float(rad.max()), 1)]); flag = False; O = []
        if (cc > .8).all():
            i = np.abs(t - P.tref).argmin(); sep = np.hypot(xi + px, eta + py); dt = np.gradient(t); v = 3600 / 21.
            dv = np.hypot(-np.gradient(xi) / dt - np.gradient(px) / dt, -np.gradient(eta) / dt - np.gradient(py) / dt) * v
            r.update(reflect_sep_mid_deg=round(float(sep[i]), 2), reflect_dv_mid_pxday=round(float(dv[i]), 1), G4_flag=bool(sep[i] < 1. and dv[i] < 3.))
        else: r['G4_flag'] = False
        for c2, w in W.items():
            if not (cc > .9).any(): continue
            g = np.where(cc > .9)[0]; xy = np.full((len(t), 2), np.nan); xy[g] = w.all_world2pix(e[g, 1:3], 0, quiet=True)
            ins = np.isfinite(xy).all(1) & (xy > -.5).all(1) & (xy < 2047.5).all(1)
            if not ins.any(): continue
            back = w.all_pix2world(xy[ins], 0); good = np.hypot((back[:, 0] - e[ins, 1]) * np.cos(np.radians(e[ins, 2])), back[:, 1] - e[ins, 2]) < .01; ii = np.where(ins)[0][good]
            if not len(ii): continue
            jo, jp = ridx(xy[ii, 0])[1], ridx(q[ii, 0])[1]; dy = xy[ii, 1] - q[ii, 1]; di = np.minimum(np.abs(jo - jp), np.abs(jo - 511 + jp)); near = on[ii] & (np.abs(dy) < 10) & (di < 10); cl = np.hypot(dy, di)
            O.append(dict(ccd=c2, frac_time=round(len(ii) / len(t), 2), x=[round(float(xy[ii[0], 0])), round(float(xy[ii[-1], 0]))], y=[round(float(xy[ii[0], 1])), round(float(xy[ii[-1], 1]))], min_row_dist=round(float(np.abs(dy).min()), 1), closest_px=round(float(cl.min()), 1), hours_flagged=int(near.sum()))); flag |= bool(near.any())
        r.update(on_ccd=O, G3_flag=flag); res.append(r)
    return res
if __name__ == '__main__':
    R = judge(P); ncov = notcov + [r['name'] for r in R if 'error' in r]
    o = dict(name=name, sector=sec, ccd=own, camera_centre=[cam.ra.deg, cam.dec.deg], corner_spread_deg=best[0], n_bodies=len(R), not_covered=ncov, G3='flag' if any(r.get('G3_flag') for r in R) else 'no flag', G4='flag' if any(r.get('G4_flag') for r in R) else 'no flag', bodies=R)
    (HERE / f'g34_{name}.json').write_text(json.dumps(o, indent=1))
    for r in R:
        if r.get('on_ccd') or r.get('G4_flag') or 'error' in r: print(json.dumps(r), flush=True)
    print(name, 'bodies', len(R), 'G3', o['G3'], 'G4', o['G4'], 'not covered', ncov, 'nearest reflected', sorted((r['reflect_sep_mid_deg'], r['name']) for r in R if 'reflect_sep_mid_deg' in r)[:3], flush=True)
