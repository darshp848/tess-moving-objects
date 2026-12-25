"""File check, line by line, against image headers read again. python check5.py FILE.psv FOLDER_p4 FOLDER_sdss FOLDER_cfht WORK OUT.json
FOLDER_sdss: sdss-RUN-CAMCOL-FIELD-BAND.fits (final release); FOLDER_cfht: 602494p.fits.fz. Dark Energy Camera headers come from the Legacy Surveys viewer.
Place = second program, error = larger of the two, magnitude = first program (r and i of the Dark Energy Camera only), time = middle of the exposure."""
import sys, os, json, math, gzip, glob, hashlib, warnings, datetime as D, requests; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.time import Time; from astropy.wcs import WCS
F, P4, SD, CF, W, O = sys.argv[1:]; raw = open(F, 'rb').read(); T = raw.decode('ascii'); os.makedirs(W, exist_ok=True); E = []; N = []; rows = []; h = None; stn = None; seen = set(); L = []; TEL = {}
A = {}; M = {}
for k in ('first', 'first2', 'first3'): A.update({n: v for n, v in json.load(open(f'{P4}/{k}.json')).items() if isinstance(v, dict) and v.get('ra')})
for k in ('', '2', '3'):
    for m in json.load(open(f'{P4}/second/measured{k}.json')): M.setdefault(m['name'], []).append(m)
if not T.startswith('# version=2022\n'): E.append('first line')
N.append(f"comment lines longer than 80 characters: {[i + 1 for i, l in enumerate(T.split(chr(10))) if l[:1] in '#!' and len(l) > 80]}")
for i, l in enumerate(T.rstrip('\n').split('\n'), 1):
    if l.startswith('! mpcCode'): stn = l.split()[-1]; TEL[stn] = []
    if l[:1] in '#!': TEL[stn].append(l) if stn else None; continue
    c = l.split('|')
    if c[0] == 'permID': h = c; continue
    if len(c) != len(h): E.append(f'line {i}: {len(c)} fields'); continue
    L.append((i, stn, dict(zip(h, c))))
def head(q):
    """middle (UTC, astropy Time), seconds, band, program, telescope, pixel scale"""
    n, p = q[2]['obsSubID'], q[2]
    px = lambda w: float(abs(__import__('numpy').linalg.det(w.pixel_scale_matrix)) ** .5 * 3600)
    if n.startswith('decam'):
        f = f'{W}/{n}.fits'
        if not os.path.exists(f):
            for t in range(4):
                r = requests.get(f'https://www.legacysurvey.org/viewer/image-data/ls-dr11/{n}', headers={'User-Agent': 'python-astro-client/1.0'}, timeout=90)
                if r.status_code == 200: break
                __import__('time').sleep(4 * 2 ** t)
            r.raise_for_status(); b = r.content; open(f, 'wb').write(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
        x = fits.open(f); g = dict(x[0].header); g1 = x[-1].header; a = Time(g['DATE-OBS'], scale='utc') if 'DATE-OBS' in g else Time(float(g['MJD-OBS']), format='mjd', scale='utc')
        return dict(mid=a + float(g['EXPTIME']) / 172800, exp=float(g['EXPTIME']), filter=str(g['FILTER']), program=g.get('PROPID'), pi=g.get('PROPOSER'), telescope=g.get('TELESCOP'), timesys=g.get('TIMESYS'), scale=px(WCS(g1)), number=g.get('EXPNUM'), start=a.isot, minus_mjdobs=(a.mjd - float(g['MJD-OBS'])) * 86400)
    if n.startswith('cfht'):
        for x in fits.open(f"{CF}/{n.split('-')[1]}p.fits.fz"):
            g = x.header
            if 'UTC-OBS' in g: break
        s = [y for y in fits.open(f"{CF}/{n.split('-')[1]}p.fits.fz")[1:]]; w = WCS(s[3].header)
        a = Time(g['DATE-OBS'] + 'T' + g['UTC-OBS'], scale='utc'); return dict(mid=a + float(g['EXPTIME']) / 172800, exp=float(g['EXPTIME']), filter=str(g['FILTER']), program=g.get('RUNID') or g.get('PROPID'), pi=g.get('PI_NAME'), telescope=g.get('TELESCOP'), timesys='UTC-OBS', scale=px(w), number=g.get('OBSID') or g.get('EXPNUM'), start=a.isot)
    g = fits.getheader(f'{SD}/{n}.fits'); w = WCS(g); y = float(w.all_world2pix(float(p['ra']), float(p['dec']), 0)[1]); u = Time(g['DATE-OBS'] + 'T' + g['TAIHMS'], scale='tai').utc
    return dict(mid=u + (y * .02633 - 26.95) / 86400, exp=float(g['EXPTIME']), filter=g['FILTER'], program='SDSS', pi=None, telescope=g.get('TELESCOP'), timesys='TAI', scale=px(w), number=g['RUN'], start=u.isot, row=y, tai_card_minus_text_s=(Time(float(g['TAI']) / 86400, format='mjd', scale='tai') - Time(g['DATE-OBS'] + 'T' + g['TAIHMS'], scale='tai')).sec)
with ThreadPoolExecutor(3) as ex: H = list(ex.map(head, L))
for (i, st, p), g in zip(L, H):
    n = p['obsSubID']; e = []; a = A[n]; s = min((z for m in M[n] for z in m['sources']), key=lambda z: math.hypot((z['ra'] - float(p['ra'])) * math.cos(math.radians(z['dec'])), z['dec'] - float(p['dec']))); er = s['err_total_arcsec']
    if p['ra'] != f"{s['ra']:.7f}" or p['dec'] != f"{s['dec']:+.7f}": e.append('place')
    if p['rmsRA'] != f"{max(a['rms'][0], er[0]):.3f}" or p['rmsDec'] != f"{max(a['rms'][1], er[1]):.3f}": e.append(f"error {p['rmsRA']} {p['rmsDec']} against {a['rms']} {er}")
    if not s.get('accepted'): e.append('second program does not accept it')
    dt = (Time(p['obsTime'].rstrip('Z'), scale='utc') - g['mid']).sec
    if abs(dt) > 1: e.append(f'time {dt:.1f} s')
    if abs(float(p['exp']) - g['exp']) > .5: e.append(f"exposure {p['exp']} against {g['exp']}")
    if p['stn'] != st or p['stn'] != {'d': 'W84', 'c': 'T14', 's': '645'}[n[0]]: e.append('station')
    b = n.split('-')[-1] if n[0] == 's' else {'Pr': 'r', 'Pi': 'i'}.get(p['band'])
    if b and g['filter'].strip()[0] != b: e.append(f"band {b} against {g['filter']}")
    if p['band'] and (p['band'] != 'P' + g['filter'][0] or abs(float(p['mag']) - a['mag']) > .006 or p['photCat'] != 'PS1_DR2' or not p['rmsMag']): e.append('magnitude')
    if str(g['number']) not in n + p['remarks']: e.append(f"number {g['number']}")
    if n[0] != 's' and str(g['program']) not in p['remarks']: e.append(f"program {g['program']} against {p['remarks']}")
    if D.datetime.fromisoformat(p['obsTime'].rstrip('Z')) > D.datetime(2026, 12, 25): e.append('date in the future')
    key = (p['stn'], p['obsTime'][:19]); e += ['twice'] if key in seen or (p['ra'], p['dec']) in seen else []; seen |= {key, (p['ra'], p['dec'])}
    if p['trkSub'] != 'TMOA36' or p['mode'] != 'CCD' or p['astCat'] != 'Gaia3': e.append('fixed fields')
    d1 = [(s['ra'] - a['ra']) * 3600 * math.cos(math.radians(s['dec'])), (s['dec'] - a['dec']) * 3600]
    if max(map(abs, d1)) > .15 or any(abs(x) > 3 * math.hypot(u, v) for x, u, v in zip(d1, a['rms'], er)): e.append('the two programs differ too much')
    rows.append(dict(line=i, image=n, file_minus_header_s=round(dt, 3), second_minus_first_arcsec=[round(x, 3) for x in d1], errors=e, header={k: (v.isot if isinstance(v, Time) else round(v, 4) if isinstance(v, float) else str(v)) for k, v in g.items()})); E += [f'line {i} {n}: {x}' for x in e]; print(i, n, e or 'ok', f'{dt:+.3f} s', g['filter'], g['program'], g['pi'], g['telescope'], f"{g['scale']:.3f}", g['exp'], g['number'], g.get('minus_mjdobs', g.get('tai_card_minus_text_s')))
sha = hashlib.sha256(raw).hexdigest(); nn = sorted({q[2]['obsTime'][:10] for q in L}); N.append(f'{len(L)} positions, {len(nn)} nights, {sum(sum(q[2]["obsTime"][:10] == d for q in L) == 1 for d in nn)} nights with one position')
print(sha[:16], 'errors', E, N); json.dump(dict(sha256=sha, errors=E, notes=N, lines=rows, comment_blocks={k: v for k, v in TEL.items()}), open(O, 'w'), indent=1)
