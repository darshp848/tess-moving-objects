"""Step 2, G3 and G4: bright moving sources on camera 1 and their electronic / optical mapping onto the peak. usage: step2b.py SECTOR"""
import sys, json, pickle, numpy as np, requests, rev, control, os, re, time
from astropy.wcs import WCS; from astropy.io import fits
from astropy.time import Time
from astropy.coordinates import SkyCoord
import astropy.units as u
UA = {'User-Agent': 'research-script/1.0'}
sec = int(sys.argv[1]); own = {11: 4, 37: 2}[sec]
s1 = json.load(open(f'step1_s{sec}.json')); d = pickle.load(open(rev.D + f'clean_s{sec}.pkl', 'rb')); t = d['r']['t']; xb, yb = d['trk']
W = {}
for ccd in (1, 2, 3, 4):
    f = rev.D + f's{sec:04d}_1_{ccd}_meta.json'
    if os.path.exists(f): W[ccd] = WCS(fits.Header.fromstring(json.load(open(f))['hdr'], sep='\n'))
print('WCS for CCDs', list(W))
# camera centre: mean of the four CCD corners that lie closest together
corn = {c: W[c].all_pix2world([[44, 0], [2091, 0], [44, 2047], [2091, 2047]], 0) for c in W}
allc = SkyCoord(np.vstack(list(corn.values()))[:, 0], np.vstack(list(corn.values()))[:, 1], unit='deg')
cen0 = SkyCoord(*W[own].all_pix2world([[1068, 1024]], 0)[0], unit='deg')
if len(W) == 4:
    best = None
    import itertools
    for combo in itertools.product(range(4), repeat=4):
        pts = SkyCoord([corn[c + 1][k][0] for c, k in enumerate(combo)], [corn[c + 1][k][1] for c, k in enumerate(combo)], unit='deg')
        v = pts.cartesian.xyz.value.mean(axis=1); m = SkyCoord(ra=np.degrees(np.arctan2(v[1], v[0])) % 360, dec=np.degrees(np.arctan2(v[2], np.hypot(v[0], v[1]))), unit='deg')
        sp = pts.separation(m).max().deg
        if best is None or sp < best[0]: best = (sp, m, combo)
    cam = best[1]; print('camera centre', cam.ra.deg, cam.dec.deg, 'corner spread deg', best[0], 'corners', best[2])
    json.dump(dict(ra=float(cam.ra.deg), dec=float(cam.dec.deg), corners=best[2]), open(f'camcen_s{sec}.json', 'w'))
else:
    cam = None
tmid = float(np.median(t)); t0, t1 = float(t.min()), float(t.max())
def gnom(ra, de):
    c = SkyCoord(ra, de, unit='deg'); off = cam.spherical_offsets_to(c) if False else None
    a = np.radians(ra); dd = np.radians(de); a0 = cam.ra.rad; d0 = cam.dec.rad
    cosc = np.sin(d0) * np.sin(dd) + np.cos(d0) * np.cos(dd) * np.cos(a - a0)
    xi = np.cos(dd) * np.sin(a - a0) / cosc; eta = (np.cos(d0) * np.sin(dd) - np.sin(d0) * np.cos(dd) * np.cos(a - a0)) / cosc
    return np.degrees(xi), np.degrees(eta), cosc
# peak in camera plane
pra, pde = W[own].all_pix2world(np.c_[xb, yb], 0).T
pxi, peta, _ = gnom(pra, pde)
print('peak camera-plane deg at mid', np.interp(tmid, t, pxi), np.interp(tmid, t, peta), 'radius', np.hypot(np.interp(tmid, t, pxi), np.interp(tmid, t, peta)))
# list of bright bodies: planets + Moon via Horizons; small bodies via sb_ident (V < 13.5) over camera field + 3 deg
bodies = [('Mercury', '199'), ('Venus', '299'), ('Moon', '301'), ('Earth', '399'), ('Mars', '499'), ('Jupiter', '599'), ('Saturn', '699'), ('Uranus', '799'), ('Neptune', '899'), ('Pluto', '999')]
def hor(cmd, step='6h'):
    p = dict(format='text', COMMAND=f"'{cmd}'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'500@-95'", START_TIME=f"'JD{2457000+t0}'", STOP_TIME=f"'JD{2457000+t1}'", STEP_SIZE=f"'{step}'",
             QUANTITIES="'1,9,20'", CSV_FORMAT='YES', ANG_FORMAT='DEG', CAL_FORMAT='JD', EXTRA_PREC='YES')
    for trial in range(3):
        try:
            r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=p, headers=UA, timeout=180); tx = r.text
            if '$$SOE' in tx: break
        except Exception as e: tx = repr(e)
        time.sleep(2)
    if '$$SOE' not in tx: return None, tx[-400:]
    rows = [l.split(',') for l in tx[tx.index('$$SOE') + 5:tx.index('$$EOE')].strip().splitlines()]
    def f(v):
        try: return float(v)
        except: return np.nan
    return np.array([[f(l[0]) - 2457000, f(l[3]), f(l[4]), f(l[5]), f(l[7])] for l in rows]), ''
# small bodies
sb = []
half = 12 * np.sqrt(2) + 3
tt = Time(tmid + 2457000, format='jd', scale='tdb').utc.strftime('%Y-%m-%d_%H:%M:%S')
def hms(v): v = (v % 360) / 15; return f"{int(v):02d}-{int((v % 1) * 60):02d}-{int(((v * 60) % 1) * 60):02d}"
def dms(v): s = 'M' if v < 0 else ''; v = abs(v); return f"{s}{int(v):02d}-{int((v % 1) * 60):02d}-{int(((v * 60) % 1) * 60):02d}"
ra_h = half / np.cos(cam.dec.rad)
for kind in ('a', 'c'):
    p = {'sb-kind': kind, 'mpc-code': '500', 'obs-time': tt, 'fov-ra-lim': hms(cam.ra.deg - ra_h) + ',' + hms(cam.ra.deg + ra_h), 'fov-dec-lim': dms(cam.dec.deg - half) + ',' + dms(cam.dec.deg + half), 'mag-required': 'true', 'vmag-lim': '13.5', 'two-pass': 'true'}
    r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=p, headers=UA, timeout=600)
    try: j = r.json()
    except Exception: print('sb_ident', kind, r.status_code, r.text[:300]); continue
    rows = j.get('data_second_pass', j.get('data_first_pass', []))
    print('sb_ident', kind, 'n', len(rows), {k: v for k, v in j.items() if not isinstance(v, list)})
    for row in rows: sb.append((row[0], kind, row[6]))
json.dump(sb, open(f'bright_sb_s{sec}.json', 'w'))
for name, kind, v in sb:
    m = re.match(r'^(\d+) ', name); des = re.search(r'\(([^)]+)\)', name)
    if kind == 'c': cmd = 'DES=' + name.split('/')[0].strip() + ';CAP;NOFRAG' if '/' in name and name[0].isdigit() else 'DES=' + (des.group(1) if des else name.strip()) + ';CAP;NOFRAG'
    else: cmd = (m.group(1) + ';') if m else 'DES=' + (des.group(1) if des else name.strip()) + ';'
    bodies.append((name, cmd))
def mapped_dist(xo, yo, xp, yp):
    """distance in (row, readout index) between a source (xo, yo) on any CCD and the peak (xp, yp): copied or mirrored index."""
    so = xo - 44; sp = xp - 44
    jo = np.where((np.floor(so / 512) % 2) == 0, so % 512, 511 - so % 512); jp = np.where((np.floor(sp / 512) % 2) == 0, sp % 512, 511 - sp % 512)
    return yo - yp, jo - jp, jo - (511 - jp)
out = []
for name, cmd in bodies:
    e, err = hor(cmd)
    if e is None: out.append(dict(name=name, error=err)); print(name, 'ERR', err[-150:].replace('\n', ' ')); continue
    xi, eta, cosc = gnom(e[:, 1], e[:, 2]); rad = np.hypot(xi, eta); rad[cosc <= 0] = 180
    rec = dict(name=name, V=float(np.nanmin(e[:, 3])), delta=float(np.nanmean(e[:, 4])), cam_radius_deg=[float(rad.min()), float(rad.max())])
    # optical reflection through the centre
    pxi_t = np.interp(e[:, 0], t, pxi); peta_t = np.interp(e[:, 0], t, peta)
    sep = np.hypot(-xi - pxi_t, -eta - peta_t); k = sep.argmin()
    dt = np.gradient(e[:, 0]); vref = np.array([-np.gradient(xi) / dt, -np.gradient(eta) / dt]) * 3600 / 21.; vpk = np.array([np.gradient(pxi_t) / dt, np.gradient(peta_t) / dt]) * 3600 / 21.
    rec.update(reflect_min_sep_deg=float(sep.min()), reflect_sep_mid_deg=float(np.interp(tmid, e[:, 0], sep)), reflect_vdiff_pxday=float(np.hypot(*(vref[:, k] - vpk[:, k]))), direct_min_sep_deg=float(np.hypot(xi - pxi_t, eta - peta_t).min()))
    # electronic: on which CCD, row and index distance
    on = []; flag = False
    for ccd, w in W.items():
        x, y = w.all_world2pix(np.c_[e[:, 1], e[:, 2]], 0, quiet=True).T
        inside = (x > 44) & (x < 2092) & (y > 0) & (y < 2048) & (cosc > 0.9)
        if inside.any():
            xp = np.interp(e[:, 0], t, xb); yp = np.interp(e[:, 0], t, yb)
            dy, dc, dm = mapped_dist(x, y, xp, yp)
            near = inside & (np.abs(dy) < 10) & ((np.abs(dc) < 10) | (np.abs(dm) < 10))
            on.append(dict(ccd=ccd, frac_time=float(inside.mean()), min_row_dist=float(np.abs(dy[inside]).min()), min_index_dist_at_row10=float(min(np.abs(dc[inside & (np.abs(dy) < 10)]).min(initial=9999), np.abs(dm[inside & (np.abs(dy) < 10)]).min(initial=9999))), flag=bool(near.any())))
            flag |= bool(near.any())
    rec.update(on_ccd=on, flag_electronic=flag, flag_optical=bool(rec['reflect_sep_mid_deg'] < 1.0 and rec['reflect_vdiff_pxday'] < 3.0))
    out.append(rec)
    print(name, 'V', round(rec['V'], 1), 'cam radius', [round(v, 1) for v in rec['cam_radius_deg']], 'on', [(o['ccd'], round(o['frac_time'], 2), round(o['min_row_dist'])) for o in on], 'refl sep', round(rec['reflect_min_sep_deg'], 2), 'flags', flag, rec['flag_optical'], flush=True)
json.dump(out, open(f'step2b_s{sec}.json', 'w'), indent=1)
