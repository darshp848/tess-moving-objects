"""Reads the header of each of the 21 images from the public servers itself and compares the middle of the exposure with arcs/positions.json.
  python headers.py positions.json FOLDER OUT.json"""
import sys, json, os, gzip, io, time, requests, warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.time import Time; from astropy.wcs import WCS
J, D, O = sys.argv[1:]; d = json.load(open(J)); P = [dict(p, object=k) for k, v in d.items() if isinstance(v, dict) for p in v.get('positions', [])]
def get(u, p=None):
    for k in range(4):
        try:
            r = requests.get(u, params=p, headers={'User-Agent': 'python-astro-client/1.0'}, timeout=90)
            if r.status_code == 200 and len(r.content) > 3000: return r.content
            e = f'HTTP {r.status_code} {r.content[:60]}'
        except Exception as x: e = repr(x)[:90]
        time.sleep(4 * 2 ** k)
    return e
def one(p):
    i = p['image']; fn = f'{D}/{p["object"]}_{i}.fits'; src = None
    if not os.path.exists(fn):
        if p['stn'] == 'T14': T = [(f"https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/{i}.fits.fz&CIRCLE={p['ra_deg']:.5f}%20{p['dec_deg']:.5f}%200.03", None)]
        elif i.startswith('decam'): T = [(f'https://www.legacysurvey.org/viewer/image-data/{l}/{i}', None) for l in ('ls-dr11', 'ls-dr10', 'ls-dr9')]
        else: T = [('https://datalab.noirlab.edu/svc/cutout', dict(col='', siaRef=f'{i}_ooi_VR_v1.fits.fz', extn=40, POS=f"{p['ra_deg']},{p['dec_deg']}", SIZE='0.02,0.02'))]
        for u, q in T:
            b = get(u, q)
            if isinstance(b, bytes): b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; open(fn, 'wb').write(b); src = u.split('?')[0]; break
        else: return dict(object=p['object'], image=i, error=b)
    h = fits.open(fn); H = {}
    for x in h: H.update({k: v for k, v in x.header.items() if k not in H and k})
    g = H.get; ex = float(g('EXPTIME')); r = dict(object=p['object'], image=i, source=src)
    for k in ('INSTRUME', 'DETECTOR', 'TELESCOP', 'OBSERVAT', 'ORIGIN', 'TIMESYS', 'DATE-OBS', 'UTC-OBS', 'MJD-OBS', 'EXPTIME', 'EXPREQ', 'SHUTOPEN', 'SHUTCLOS', 'FILTER', 'EXPNUM', 'OBSID', 'PROPID', 'RUNID', 'PROPOSER', 'PI_NAME', 'DTPI', 'DTPROPID', 'OBJECT', 'OBSTYPE', 'EXTNAME', 'CCDNUM', 'AIRMASS', 'TRACK', 'TELSTAT', 'ORBITCMP'): 
        if g(k) is not None: r[k] = str(g(k)).strip()
    if p['stn'] == 'T14': s = Time(r['DATE-OBS'] + 'T' + r['UTC-OBS'].zfill(11), scale='utc'); a = 'DATE-OBS+UTC-OBS'
    else: s = Time(r['DATE-OBS'][:26], scale='utc'); a = 'DATE-OBS'
    m = s + ex / 172800; r['middle_utc'] = m.isot; r['start_minus_MJD_OBS_s'] = round((s.mjd - float(g('MJD-OBS'))) * 86400, 2) if g('MJD-OBS') else None
    if g('SHUTOPEN') and 'T' in str(g('SHUTOPEN')): a1, b1 = Time(g('SHUTOPEN')), Time(g('SHUTCLOS')); r['shutter_middle_utc'] = (a1 + (b1 - a1) / 2).isot
    r['arcs_minus_header_s'] = round((Time(p['utc_mid'].rstrip('Z'), scale='utc') - m).sec, 3); r['arcs'] = {k: p[k] for k in ('stn', 'band', 'exptime_s', 'program', 'expnum', 'chip')}; return r
with ThreadPoolExecutor(4) as e: R = list(e.map(one, P))
json.dump(R, open(O, 'w'), indent=1)
for r in R: print(r['object'], r['image'], r.get('error') or [r.get(k) for k in ('middle_utc', 'arcs_minus_header_s', 'start_minus_MJD_OBS_s', 'EXPTIME', 'FILTER', 'TIMESYS', 'PROPID', 'RUNID', 'PROPOSER', 'OBJECT', 'TELESCOP', 'INSTRUME', 'EXTNAME', 'shutter_middle_utc')])
