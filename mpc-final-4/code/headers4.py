"""Headers of the images of the file, read again from the public servers: middle of the exposure = start + half the exposure time.
  python headers4.py FILE.psv POSITIONS.json(three-1) FOLDER OUT.json
Dark Energy Camera images of the Legacy Surveys: the header of the image that the viewer serves. 1 September 2016: the raw image at the NOIRLab Data Lab. VST: the header at the ESO archive."""
import sys, json, os, gzip, html, time, re, requests, warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.time import Time
F, J, D, O = sys.argv[1:]; os.makedirs(D, exist_ok=True); h = None; P = []
for l in open(F):
    c = l.rstrip('\n').split('|')
    if c[0] == 'permID': h = c
    elif h and l.strip() and l[0] not in '#!': P.append(dict(zip(h, c)))
A = json.load(open(J))['A35']; A = A['positions'] if isinstance(A, dict) else A; A = {a['image']: a for a in A}
def get(u, **k):
    for i in range(4):
        try:
            r = requests.request(k.pop('method', 'GET'), u, headers={'User-Agent': 'python-astro-client/1.0'}, timeout=60, **k)
            if r.status_code == 200: return r
            e = f'HTTP {r.status_code}'
        except Exception as x: e = repr(x)[:90]
        time.sleep(2 * 2 ** i)
    raise RuntimeError(e + ' ' + u[:80])
KEY = ('INSTRUME', 'TELESCOP', 'OBSERVAT', 'TIMESYS', 'DATE-OBS', 'MJD-OBS', 'EXPTIME', 'FILTER', 'EXPNUM', 'PROPID', 'PROPOSER', 'DTPI', 'OBJECT', 'OBSTYPE', 'RA', 'DEC')
def one(p):
    i = p['obsSubID']; r = dict(image=i); 
    try:
        if p['stn'] == 'X11':
            t = html.unescape(get('https://archive.eso.org/hdr?DpId=' + i).text); open(f'{D}/{i.replace(":","_")}.txt', 'w').write(t); g = {}
            for m in re.finditer(r'^(HIERARCH ESO [\w .-]+?|[\w-]+)\s*=\s*(\'[^\']*\'|[^/\n]+)', t, re.M): g.setdefault(m[1].strip(), m[2].strip().strip("'").strip())
            r.update({k: g[k] for k in KEY if k in g}); r['FILTER'] = next((v for k, v in g.items() if 'FILT1 NAME' in k), None); r['PROPID'] = g.get('HIERARCH ESO OBS PROG ID'); r['OBJECT'] = g.get('OBJECT'); r['source'] = 'archive.eso.org/hdr'
        elif i == 'c4d_160901_020914':
            a = A[i]; f = f'{D}/{i}.fits'
            if not os.path.exists(f): open(f, 'wb').write(get('https://datalab.noirlab.edu/svc/cutout', params=dict(col='', siaRef=i + '_ori.fits.fz', extn=1, POS=f"{a['ra_deg']},{a['dec_deg']}", SIZE='0.03,0.03')).content)
            for x in fits.open(f):
                for k in KEY + ('TELRA', 'TELDEC'):
                    if k in x.header: r.setdefault(k, str(x.header[k]).strip())
            r['source'] = 'datalab.noirlab.edu/svc/cutout (raw image)'
        else:
            a = A[i]; f = f"{D}/{i}.fits"
            if not os.path.exists(f):
                b = get(f"https://www.legacysurvey.org/viewer/image-data/ls-dr11/decam-{a['expnum']}-{a['chip']}").content; open(f, 'wb').write(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
            for x in fits.open(f):
                for k in KEY:
                    if k in x.header: r.setdefault(k, str(x.header[k]).strip())
            r['source'] = 'www.legacysurvey.org/viewer/image-data/ls-dr11'
        m = Time(r['DATE-OBS'][:26], scale='utc') + float(r['EXPTIME']) / 172800; r['middle_utc'] = m.isot; r['file_minus_header_s'] = round((Time(p['obsTime'].rstrip('Z'), scale='utc') - m).sec, 4)
        if 'MJD-OBS' in r: r['DATE_OBS_minus_MJD_OBS_s'] = round((Time(r['DATE-OBS'][:26], scale='utc').mjd - float(r['MJD-OBS'])) * 86400, 3)
    except Exception as x: r['error'] = repr(x)[:200]
    return r
with ThreadPoolExecutor(3) as e: R = list(e.map(one, P))
json.dump(R, open(O, 'w'), indent=1)
for r in R: print(r['image'], r.get('error') or [r.get(k) for k in ('middle_utc', 'file_minus_header_s', 'DATE_OBS_minus_MJD_OBS_s', 'EXPTIME', 'FILTER', 'TIMESYS', 'PROPID', 'EXPNUM', 'PROPOSER', 'OBJECT', 'TELESCOP')])
