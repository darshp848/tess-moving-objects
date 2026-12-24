"""One retry of the services that failed in ident.py (JPL sb_ident 2016-02-11, SkyBoT both nights). No further retries."""
import json, requests, numpy as np
from astropy.time import Time
W = '/home/user/work/fu_review2/'; S = requests.Session(); S.headers['User-Agent'] = 'python-requests'; M = json.load(open(W + 'measured.json')); out = {}
def hms(x, sep='-'):
    s = '' if x >= 0 else 'M'; x = abs(x); h = int(x); m = int((x - h) * 60); return f'{s}{h:02d}{sep}{m:02d}{sep}{(x - h - m / 60) * 3600:05.2f}'
for n in ('ksb_160211_070222', 'ksb_180221_090025'):
    m = M[n]; t = Time(m['mjd_mid_header'], format='mjd').strftime('%Y-%m-%d_%H:%M:%S')
    if n == 'ksb_160211_070222':
        try:
            r = S.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params={'sb-kind': 'a', 'mpc-code': '695', 'obs-time': t, 'fov-ra-center': hms(m['ra'] / 15), 'fov-dec-center': hms(m['dec']), 'fov-ra-hwidth': '0.1', 'fov-dec-hwidth': '0.1', 'two-pass': 'true', 'mag-required': 'false'}, timeout=(15, 200)).json()
            out['sb_ident_' + n] = dict(n_first=r.get('n_first_pass'), n_second=r.get('n_second_pass'), rows=(r.get('data_second_pass') or [])[:30], err=r.get('message'))
        except Exception as x: out['sb_ident_' + n] = dict(fail=repr(x)[:200])
    try:
        r = S.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': f'{m["mjd_mid_header"] + 2400000.5:.6f}', '-ra': f'{m["ra"]:.5f}', '-dec': f'{m["dec"]:.5f}', '-rd': '0.1', '-mime': 'text', '-output': 'object', '-loc': '695', '-filter': '0', '-objFilter': '111', '-from': 'review', '-refsys': 'EQJ2000'}, timeout=(15, 120))
        out['skybot_' + n] = dict(status=r.status_code, text=r.text[:2500])
    except Exception as x: out['skybot_' + n] = dict(fail=repr(x)[:200])
    json.dump(out, open(W + 'ident_retry.json', 'w'), indent=1)
print(json.dumps(out, indent=0)[:5000])
