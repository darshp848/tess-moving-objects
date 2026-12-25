"""Reviewer check: fixed catalogue sources and known asteroids at each P4 place. Sequential requests, generic client name, backoff.
Pan-STARRS DR1 (VizieR II/349), Gaia DR3 (I/355), Legacy Surveys viewer catalogue (dr10, dr9), JPL sb_ident at the true time and site."""
import json, time, sys, requests, numpy as np
from astropy.time import Time
S = requests.Session(); S.headers['User-Agent'] = 'generic-research-client/1.0'
def get(url, params=None, tries=3, timeout=60):
    for k in range(tries):
        try:
            r = S.get(url, params=params, timeout=(15, timeout))
            if r.ok: return r
            er = r.status_code
        except requests.RequestException as e: er = type(e).__name__
        time.sleep(3 + 5 * k)
    return er
G = json.load(open('/home/user/tess-moving-objects/survey-p/follow/P4r2/chain.json'))['ground']
try:
    for im in json.load(open('/home/user/tess-moving-objects/survey-p/follow/P4r3/result.json'))['images']:
        for h in im.get('hits', []): G.append(dict(archive='DECAM', jd=h['jd'], ra=h['ra'], dec=h['dec'], sn=h['sn'], tag=im['image']))
except Exception as e: print('no round 3', e)
OUT = '/home/user/tess-moving-objects/survey-p/follow/P4review/d_catalogues.json'
try: R = json.load(open(OUT))
except Exception: R = {}
def viz(cat, ra, de, rs, cols):
    r = get(f'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source={cat}&-c={ra:.6f}{de:+.6f}&-c.rs={rs}&-out=_r,{cols}&-out.max=50')
    if not hasattr(r, 'text'): return f'error {r}'
    return [l.split('\t') for l in r.text.splitlines() if l[:1].isdigit() or l[:1] == ' ' and l.strip()[:1].isdigit()]
for g in G:
    k = f"{g['archive']} {Time(g['jd'], format='jd').iso[:16]}"
    if k in R and 'jpl' in R[k]: continue
    row = dict(ra=g['ra'], dec=g['dec'], sn=g['sn'])
    row['ps1_within_6'] = viz('II/349/ps1', g['ra'], g['dec'], 6, 'gmag,rmag,imag,Nd')
    row['gaia_within_15'] = viz('I/355/gaiadr3', g['ra'], g['dec'], 15, 'Gmag')
    for lay in ('ls-dr10', 'ls-dr9'):
        r = get(f'https://www.legacysurvey.org/viewer/{lay}/cat.json', dict(ralo=g['ra'] - .0017, rahi=g['ra'] + .0017, declo=g['dec'] - .0016, dechi=g['dec'] + .0016), tries=2)
        try:
            q = r.json(); row[lay] = sorted([(round(float(np.hypot((a[0] - g['ra']) * np.cos(np.radians(g['dec'])), a[1] - g['dec']) * 3600), 1), q.get('sourcetype', [None] * 999)[i] if isinstance(q.get('sourcetype'), list) else None, {b: round(float(22.5 - 2.5 * np.log10(max(v, 1e-3))), 1) for b, v in (q['fluxes'][i] if 'fluxes' in q else {}).items()}) for i, a in enumerate(q['rd'])])[:5]
        except Exception as e: row[lay] = f'error {r if not hasattr(r, "status_code") else r.status_code} {repr(e)[:60]}'
    t = Time(g['jd'], format='jd'); ra_h = g['ra'] / 15; hh = int(ra_h); mm = int((ra_h - hh) * 60); ss = ((ra_h - hh) * 60 - mm) * 60; dd = int(g['dec']); dm = int((g['dec'] - dd) * 60); ds = ((g['dec'] - dd) * 60 - dm) * 60
    r = get('https://ssd-api.jpl.nasa.gov/sb_ident.api', {'sb-kind': 'a', 'mpc-code': 'W84' if g['archive'] == 'DECAM' else 'G96', 'obs-time': t.iso[:19].replace(' ', '_'), 'mag-required': 'true', 'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false', 'fov-ra-center': f'{hh:02d}-{mm:02d}-{ss:05.2f}', 'fov-dec-center': f'{dd:02d}-{dm:02d}-{ds:04.1f}', 'fov-ra-hwidth': '0.05', 'fov-dec-hwidth': '0.05'}, timeout=200)
    try: q = r.json(); row['jpl'] = [(d[0], float(d[5]), d[6]) for d in q.get('data_second_pass', [])]
    except Exception as e: row['jpl'] = f'error {r if not hasattr(r, "status_code") else r.status_code}'
    R[k] = row; json.dump(R, open(OUT, 'w'), indent=0); print(time.strftime('%H:%M:%S', time.gmtime()), k, json.dumps(row)[:900], flush=True)
