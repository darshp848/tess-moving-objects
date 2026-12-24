"""Independent time check of the DECam lines: start and exposure time from tables at NOIRLab's Astro Data Lab (public TAP), two requests in all.
Middle = start + half the exposure, compared with obsTime of the files.   python times_datalab.py OUT.json"""
import sys, csv, io, re, json, urllib.parse, urllib.request, datetime as D, time
from pathlib import Path
H = Path(__file__).resolve().parents[2] / 'assistant/report/mpc-final'; L = {}
for f in sorted(H.glob('TMOA*.psv')):
    for l in open(f):
        m = re.search(r'\|(c4d_\w+)\|CCD\|W84\|([^|]+)Z\|.*expnum (\d+)', l)
        if m: L[int(m[3])] = (f.stem, m[1], D.datetime.fromisoformat(m[2]))
R = {}
def q(s):
    u = 'https://datalab.noirlab.edu/tap/sync?' + urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s))
    return list(csv.DictReader(io.StringIO(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-astro-client/1.0'}), timeout=60).read().decode())))
ids = ','.join(map(str, L))
for name, s in (('nsc_dr2.exposure', f'SELECT expnum,dateobs,exptime FROM nsc_dr2.exposure WHERE expnum IN ({ids})'), ('ls_dr11.ccds_annotated', f"SELECT DISTINCT expnum,mjd_obs,exptime FROM ls_dr11.ccds_annotated WHERE camera='decam' AND expnum IN ({ids})")):
    try: A = q(s)
    except Exception as e: print(name, repr(e)[:200], getattr(e, 'read', lambda: b'')()[:300]); continue
    if A and 'expnum' not in A[0]: print(name, 'answer not usable', str(A[0])[:300]); continue
    for r in A:
        st = D.datetime.fromisoformat(r['dateobs'].replace('T', ' ').rstrip('Z')[:26]) if 'dateobs' in r else D.datetime(1858, 11, 17) + D.timedelta(days=float(r['mjd_obs']))
        o, im, t = L[int(r['expnum'])]; R.setdefault(im, dict(object=o))[name] = round((st + D.timedelta(seconds=float(r['exptime']) / 2) - t).total_seconds(), 3)
    print(name, len(A)); time.sleep(1)
for o in sorted({v[0] for v in L.values()}):
    x = [i for i, v in enumerate(L.values()) if v[0] == o]; ims = [v[1] for v in L.values() if v[0] == o]; d = [e for i in ims for k, e in R.get(i, {}).items() if k != 'object']; print(o, len(ims), 'found', sum(i in R for i in ims), 'largest', max(map(abs, d), default=None), 'missing', [i for i in ims if i not in R])
json.dump(R, open(sys.argv[1], 'w'), indent=1)
