"""Known asteroids on the same raw chips: measured minus JPL Horizons place at the header's middle time, along and across the motion. Gives the clock error.
clock.py ; asteroid list from IMCCE SkyBoT (cone, public), places from Horizons."""
import os, sys, io, json, csv, requests, numpy as np, warnings; warnings.filterwarnings('ignore'); sys.argv = ['x', os.environ['S'] + '/ours4.json', 'where0']
import dlraw, dec16, tie, core; from astropy.time import Time; from astropy.io import fits
S = os.environ['S']; UA = tie.UA
def bot(ra, de, jd, loc, r=.16):
    t = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ra': ra, '-dec': de, '-rd': r, '-ep': jd, '-loc': loc, '-mime': 'text', '-output': 'all', '-filter': 2, '-objFilter': 110, '-from': 'client'}, headers=UA, timeout=60).text; return [[x.strip() for x in l.split('|')] for l in t.splitlines() if l and l[0] != '#' and l.count('|') > 8]
def hor(n, name, stn, jd):
    c = f"'{n};'" if n.strip('- ') else f"'DES={name};'"; t = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='text', COMMAND=c, OBJ_DATA='NO', EPHEM_TYPE='OBSERVER', CENTER=f"'{stn}@399'", TLIST=f"'{jd:.8f}'", QUANTITIES="'1,3,9,36'", ANG_FORMAT='DEG', EXTRA_PREC='YES', CSV_FORMAT='YES'), headers=UA, timeout=60).text
    if '$$SOE' not in t: return None
    q = [x.strip() for x in t.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')]; v = [x for x in q[1:] if x not in ('', '*', 'm', 'A', 'C', 'N')]; return [float(x) for x in v if x.replace('.', '').replace('-', '').replace('+', '').isdigit()]
def chips():
    import glob
    from imgs import Arr
    for ref, e in json.loads(os.environ.get('REFS', '[["c4d_170220_025053_ori", 43]]')):
        d, b, w, h = dec16.read(ref, e); ex = float(h['EXPTIME']); mid = Time(h['DATE-OBS']).mjd + ex / 172800; C = tie.make(ref, d, b, w, ex, mid, 26.8, .2626, 1., 1, 60, None, 2); yield C, 'W84', '807'
    import vst
    f = sorted(glob.glob(S + '/eso/*.fz'))[1]; H = fits.open(f); d, b, w = vst.raw(H, 'ESO_CCD_#67'); mid = float(H[0].header['MJD-OBS']) + 120 / 86400; yield tie.make('VST 2', d, b, w, 240., mid, 23.65, .2134, 2.17, 1, 60, None, 2), '309', '309'
out = []
for C, stn, loc in chips():
    ny, nx = C.a.shape; a, d = C.sky(nx / 2, ny / 2); jd = C.mjd + 2400000.5
    try: L = bot(a, d, jd, loc)
    except Exception as x: print(C.name, 'skybot', repr(x)[:80]); continue
    print(C.name, 'asteroids', len(L), flush=True); n = 0
    for r in sorted(L, key=lambda r: float(r[5]) if len(r) > 5 and r[5].replace('.', '').isdigit() else 99):
        if n >= 5: break
        try: q = hor(r[0], r[1], stn, jd)
        except Exception as x: print(repr(x)[:60]); continue
        if not q or len(q) < 5: continue
        ra, de, dra, dde, mag = q[:5]; x, y = C.pix(ra, de)[0]
        if not (25 < x < nx - 25 and 25 < y < ny - 25) or mag > 22.3: continue
        i, j = int(round(x)), int(round(y)); Z = np.nan_to_num(C.sn[j - 9:j + 10, i - 9:i + 10], nan=-9); k = np.unravel_index(Z.argmax(), Z.shape); m = tie.measure(C, i + k[1] - 9, j + k[0] - 9, 'r')
        if not m or m['sn'] < 6: continue
        e, nn = (m['ra'] - ra) * np.cos(np.radians(de)) * 3600, (m['dec'] - de) * 3600; v = np.hypot(dra, dde); al, ac = (e * dra + nn * dde) / v, (e * dde - nn * dra) / v; n += 1; o = dict(image=C.name, asteroid=r[1], V=mag, sn=m['sn'], rate=round(v, 1), along=round(al, 2), across=round(ac, 2), clock_s=round(al / v * 3600, 1), clock_err=round(m['rms'][0] / v * 3600, 1), jpl_3sigma=q[5:7]); out.append(o); print('  ', o, flush=True)
json.dump(out, open('../results/clock2.json', 'w'), indent=0)
