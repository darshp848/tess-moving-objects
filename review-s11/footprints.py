"""One WCS header per camera/CCD for every TESS sector in the public bucket (first, middle and last day), for footprint tests. Resumable. At most 4 parallel requests."""
import re, json, os, requests, threading, time, sys
from concurrent.futures import ThreadPoolExecutor
B = 'https://stpubdata.s3.amazonaws.com/'; UA = {'User-Agent': 'research-script/1.0'}
OUT = '/home/user/s11data/footprints.json'
tls = threading.local()
def get(url, **kw):
    if not hasattr(tls, 's'): tls.s = requests.Session()
    for trial in range(4):
        try:
            r = tls.s.get(url, headers={**UA, **kw.get('headers', {})}, timeout=(10, 60)); r.raise_for_status(); return r
        except Exception as e:
            if trial == 3: raise
            time.sleep(1 + trial)
def ls(prefix, delim=True, maxk=1000):
    r = get(B + f'?list-type=2&prefix={prefix}' + ('&delimiter=/' if delim else '') + f'&max-keys={maxk}')
    return re.findall(r'<Prefix>([^<]+)</Prefix>', r.text)[1:] if delim else re.findall(r'<Key>([^<]+)</Key>', r.text)
secs = sorted(int(re.search(r's(\d{4})/', p).group(1)) for p in ls('tess/public/ffi/') if re.search(r's(\d{4})/', p))
print('sectors', secs[0], secs[-1], len(secs), flush=True)
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
def one(args):
    sec, day, cam, ccd, which = args
    keys = ls(f'{day}{cam}-{ccd}/', delim=False, maxk=3)
    keys = [k for k in keys if k.endswith('ffic.fits')]
    if not keys: return None
    raw = get(B + keys[0], headers={'Range': 'bytes=0-28799'}).content.decode('ascii', 'replace')
    return (f'{sec}_{cam}_{ccd}_{which}', dict(key=keys[0], raw=raw))
for sec in secs:
    if str(sec) in res: continue
    days = []
    for y in ls(f'tess/public/ffi/s{sec:04d}/'): days += ls(y)
    days = sorted(days)
    if not days: continue
    pick = [(days[1 if len(days) > 2 else 0], 'a'), (days[len(days) // 2], 'm'), (days[-2 if len(days) > 2 else -1], 'z')]
    jobs = [(sec, d, cam, ccd, wh) for d, wh in pick for cam in (1, 2, 3, 4) for ccd in (1, 2, 3, 4)]
    with ThreadPoolExecutor(4) as pool: got = [g for g in pool.map(one, jobs) if g]
    res[str(sec)] = dict(got)
    json.dump(res, open(OUT + '.tmp', 'w')); os.replace(OUT + '.tmp', OUT)
    print(sec, len(got), flush=True)
print('done')
