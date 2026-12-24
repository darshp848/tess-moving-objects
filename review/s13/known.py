"""Step 4: JPL small-body identification (sb_ident API), observer W84, box of 2 arcmin half-width, asteroids and comets,
at three of my image times per object, centred on my measured place."""
import json, time, os, requests
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
R = [r for r in json.load(open(HERE + 'my_positions.json'))['images'] if r.get('found')]
PICK = {'p1': ['c4d_180713_041303', 'c4d_190606_084903', 'c4d_221009_024630'], 'p2': ['c4d_190517_073453', 'c4d_191005_013804', 'c4d_240627_082800']}
S = requests.Session(); S.headers['User-Agent'] = 'astro-research-client/1.0'; out = []
for obj, names in PICK.items():
    for r in R:
        if r['object'] != obj or r['exposure'] not in names: continue
        ra, de = r['ra_deg'], r['dec_deg']; h = ra / 15; a = abs(de)
        rs = '%02d-%02d-%05.2f' % (int(h), int(h * 60 % 60), h * 3600 % 60); ds = ('M' if de < 0 else '') + '%02d-%02d-%04.1f' % (int(a), int(a * 60 % 60), a * 3600 % 60)
        ts = r['mid_utc'][:19].replace('T', '_')
        for kind in ('a', 'c'):
            q = {'sb-kind': kind, 'mpc-code': 'W84', 'obs-time': ts, 'fov-ra-center': rs, 'fov-dec-center': ds, 'fov-ra-hwidth': 0.0334, 'fov-dec-hwidth': 0.0334, 'two-pass': 'true', 'mag-required': 'false'}
            rr = None
            for i in range(4):
                try: rr = S.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, timeout=(10, 180)); break
                except requests.RequestException as e: time.sleep(5)
            j = rr.json() if rr is not None and rr.status_code == 200 else dict(error=None if rr is None else rr.status_code, text=None if rr is None else rr.text[:300])
            rec = dict(object=obj, exposure=r['exposure'], time=ts, ra=ra, dec=de, centre_sent=[rs, ds], kind=kind, n_first_pass=j.get('n_first_pass'), n_second_pass=j.get('n_second_pass'), fields=j.get('fields_second') or j.get('fields_first'),
                       found=j.get('data_second_pass'), first_pass=j.get('data_first_pass'), error=j.get('error'), text=j.get('text'), signature=j.get('signature'), asked=time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()))
            rec.pop('first_pass')   # thousands of rows; not kept
            out.append(rec); print(obj, ts, kind, rs, ds, {k: rec[k] for k in ('n_first_pass', 'n_second_pass', 'found', 'error', 'text', 'signature')}, flush=True)
            json.dump(out, open(HERE + 'jpl_ident.json', 'w'), indent=1)
