"""Two outside checks with JPL services, independent of the local database.

  python tools/k/outside.py KNOWN_DATADIR    (after desk.py)   -> results/known-desk/outside.json

1. sb_ident: every unmatched peak with z >= 8 that passed the cuts. Box of +-0.06 deg at the middle of the track, seen from TESS.
2. Horizons: every NEAR candidate with a designation, at five times; keeps non-gravitational forces of comets.
"""
import csv, json, re, sys, time, requests
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
from desk import *
from known import horizons


def sex(v, hours=False):
    s = '-' if v < 0 else ''; v = abs(v) / (15 if hours else 1)
    sec = round(v * 3600, 1); h, sec = divmod(sec, 3600); m, sec = divmod(sec, 60)
    return ('M' if s else '') + f'{int(h):02}-{int(m):02}-{sec:04.1f}'


def ident(K, ra, dec, btjd, hw=.06):
    jd = btjd + 2457000.; x = K.obs(jd) - K.sun(jd)
    iso = datetime.fromtimestamp((jd - 2440587.5) * 86400 - 69.18, timezone.utc).strftime('%Y-%m-%d_%H:%M:%S')
    q = {'xobs-hel': ','.join(f'{v:.10f}' for v in x), 'obs-time': iso, 'fov-ra-center': sex(ra, True), 'fov-dec-center': sex(dec),
         'fov-ra-hwidth': hw, 'fov-dec-hwidth': hw, 'two-pass': 'true', 'suppress-first-pass': 'true'}
    for i in range(4):
        try:
            r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=240)
            if r.status_code == 200: return r.json()
            err = f'{r.status_code} {r.text[:150]}'
        except (requests.RequestException, ValueError) as e: err = repr(e)
        time.sleep(3 + 5 * i)
    return dict(error=err)


def command(name):
    m = re.match(r'^\((\d+)\)', name)
    if m: return f"'{m[1]};'"
    m = re.match(r'^([CPADXI]/\d{4} [A-Z]+\d*(-[A-Z]+)?)', name)
    if m: return f"'DES={m[1]};CAP;NOFRAG'"
    m = re.match(r'^(\d+[PDI])[/ ]', name + ' ')
    if m: return f"'DES={m[1]};CAP;NOFRAG'"
    if re.match(r'^\d{4} [A-Z]{2}\d*$', name): return f"'DES={name};'"
    return None


def horizons_px(K, field, mode, h, name):
    cmd = command(name)
    if not cmd: return None
    p = track(field, h); t = np.array(p['btjd'])[::2]
    txt = horizons(COMMAND=cmd, OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'500@-95'", TLIST=' '.join(f"'{x+2457000}'" for x in t),
                   TIME_TYPE='TT', QUANTITIES="'1'", CSV_FORMAT='YES', ANG_FORMAT='DEG', EXTRA_PREC='YES')
    if '$$SOE' not in txt: return dict(error=txt[-200:])
    L = [l.split(',') for l in txt.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
    U = vec(np.array([float(l[3]) for l in L]), np.array([float(l[4]) for l in L]))
    d = ang(U, vec(np.array(p['ra'])[::2], np.array(p['dec'])[::2])) * 3600 / 21
    return dict(sep_px=np.round(d, 2).tolist())


def main(D):
    peaks, _ = collect(); K = Known(D); f = OUT / 'outside.json'
    done = json.loads(f.read_text()) if f.exists() else dict(ident={}, horizons={})
    checks = json.loads((OUT / 'checks.json').read_text())
    todo = sorted([(a, m, h) for (a, m), L in peaks.items() for h in L if h.get('good') and key(a, m, h) in checks], key=lambda v: -v[2]['z'])
    jobs = []
    for a, m, h in todo:
        k = key(a, m, h); c = checks[k]; best = c['cands'][0] if c['cands'] else None
        if best and best['cls'] == 'NEAR' and k not in done['horizons']:
            try:
                r = horizons_px(K, a, m, h, best['name'])
                if r and 'error' not in r: done['horizons'][k] = dict(r, name=best['name'], t=now()); print('HZ', k, best['name'], r['sep_px'], flush=True)
            except Exception as e: print('ERR', k, repr(e), flush=True)
        if (not best or best['sure'] != 'match') and h['z'] >= 8 and k not in done['ident']: jobs.append((k, c))
    f.write_text(json.dumps(done))
    for _, c in jobs: K.obs(c['btjd'] + 2457000.), K.sun(c['btjd'] + 2457000.)       # fill the caches before the threads
    with ThreadPoolExecutor(3) as ex:
        fut = {ex.submit(ident, K, c['ra'], c['dec'], c['btjd']): k for k, c in jobs}
        for q in as_completed(fut):
            k = fut[q]
            try: r = q.result()
            except Exception as e: print('ERR', k, repr(e), flush=True); continue
            if 'error' in r: print('IDENT error', k, r['error'], flush=True); continue
            done['ident'][k] = dict(n=r.get('n_second_pass'), fields=r.get('fields_second'), data=r.get('data_second_pass'), t=now())
            f.write_text(json.dumps(done)); print('ID', k, len(done['ident']), 'of', len(jobs), flush=True)
    f.write_text(json.dumps(done)); print('OUTSIDE', now(), 'ident', len(done['ident']), 'horizons', len(done['horizons']))


if __name__ == '__main__':
    main(sys.argv[1])
