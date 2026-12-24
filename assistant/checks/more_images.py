"""Archive index only: public DECam exposures of 60 s or more whose field holds the place of the object on that date."""
import datetime, json, math, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'pylib')
import numpy as np
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; API = 'https://astroarchive.noirlab.edu/api/'
def find(s, out=('md5sum', 'archive_filename', 'proc_type', 'dateobs_center', 'exposure', 'ifilter', 'ra_center', 'dec_center', 'release_date')):
    for k in (1, 2, 3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(API + 'adv_search/find/?limit=8000', data=json.dumps({'outfields': list(out), 'search': s}).encode(), headers=H), timeout=50).read())[1:]
        except Exception as e: err = f'{type(e).__name__} {str(e)[:90]}'; time.sleep(2 * k)
    raise RuntimeError(err)
J = lambda s: datetime.date.fromisoformat(s).toordinal()
# places from the main run's request; quadratic or cubic through them, good to a few tenths of a degree, enough to pick fields
S11 = [('2018-03-15', 223.9631, -29.7224), ('2018-04-10', 222.0361, -29.6920), ('2018-05-23', 218.24392, -29.08672), ('2018-06-15', 216.4847, -28.6130), ('2018-07-13', 214.95292, -28.06763), ('2018-08-10', 214.2619, -27.7108)]
t = np.array([J(a) for a, _, _ in S11], float); m = t.mean(); FA, FD = np.polyfit(t - m, [a[1] for a in S11], 4), np.polyfit(t - m, [a[2] for a in S11], 4)
def s11(lo, hi):
    r = find([['instrument', 'decam'], ['proc_type', 'instcal', 'raw'], ['prod_type', 'image'], ['caldat', lo, hi], ['exposure', 60, 2000], ['ra_center', 212.5, 225.5], ['dec_center', -31.2, -26.4]]); K = {}
    for x in r:
        d = datetime.datetime.fromisoformat(str(x['dateobs_center'])[:19]); u = d.toordinal() + d.hour / 24 - m; a, b = np.polyval(FA, u), np.polyval(FD, u); s = math.hypot((x['ra_center'] - a) * math.cos(math.radians(b)), x['dec_center'] - b)
        n = x['archive_filename'].split('/')[-1][:17]
        if s < 1.15 and (n not in K or x['proc_type'] == 'instcal'): K[n] = (round(s, 2), str(x['ifilter'])[:4].strip(), x['exposure'], x['proc_type'], str(x['release_date'])[:10], round(float(a), 3), round(float(b), 3))
    return f'S11 {lo} to {hi}: {len(r)} files in the box, {len(K)} exposures hold the place', K
def s2(night):
    r = find([['instrument', 'decam'], ['proc_type', 'instcal'], ['prod_type', 'image'], ['caldat', night, night], ['ra_center', 8.5, 13.2], ['dec_center', -9.5, -4.8]]); K = {}
    for x in r:
        s = math.hypot((x['ra_center'] - 10.83) * math.cos(math.radians(7.15)), x['dec_center'] + 7.15); K[x['archive_filename'].split('/')[-1][:17]] = (round(s, 2), str(x['ifilter'])[:4].strip(), x['exposure'], str(x['dateobs_center'])[:16], round(x['ra_center'], 3), round(x['dec_center'], 3))
    return f'S2 night {night}: {len(K)} exposures within the box', dict(sorted(K.items(), key=lambda z: z[1][0])[:12])
def named(n, night):
    r = find([['instrument', 'decam'], ['caldat', night, night], ['archive_filename', n, 'contains']]); return f'S2 named image {n}', {x['archive_filename'].split('/')[-1]: (x['proc_type'], str(x['dateobs_center'])[:19], x['exposure'], x['ra_center'], x['dec_center']) for x in r[:4]}
JOBS = [lambda: s2('2019-10-07'), lambda: s2('2019-10-08'), lambda: named('c4d_191008_042805', '2019-10-07'), lambda: named('c4d_191009_030209', '2019-10-08'), lambda: s11('2018-03-01', '2018-04-30'), lambda: s11('2018-05-01', '2018-06-30'), lambda: s11('2018-07-01', '2018-08-31')]
def run(f):
    try: return f()
    except Exception as e: return f'FAILED {type(e).__name__} {str(e)[:120]}', {}
OUT = {}
with ThreadPoolExecutor(2) as ex:
    for head, K in ex.map(run, JOBS):
        print(head, f'{time.time() - T0:.0f} s'); OUT[head] = K
        for n, v in sorted(K.items())[:24]: print('   ', n, *v)
json.dump(OUT, open('more_images.json', 'w'), indent=1)
