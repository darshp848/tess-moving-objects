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
