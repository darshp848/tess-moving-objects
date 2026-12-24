"""Step 6: known objects. (a) JPL sb_ident at the peak's place at three dates in each sector, 1 deg box, no magnitude limit, asteroids and comets.
(b) JPL SBDB: all bodies with i 135-165 deg or q > 8 au; elements compared with my fit. (c) MPC CometEls.txt and Distant.txt the same way."""
import json, numpy as np, requests, time
from astropy.time import Time
UA = {'User-Agent': 'research-script/1.0'}
f2 = json.load(open('fit2.json')); hb = f2['helio_best']
out = {}
def hms(v): v = (v % 360) / 15; return f"{int(v):02d}-{int((v % 1) * 60):02d}-{((v * 60) % 1) * 60:05.2f}"
def dms(v): s = 'M' if v < 0 else ''; v = abs(v); return f"{s}{int(v):02d}-{int((v % 1) * 60):02d}-{((v * 60) % 1) * 60:04.1f}"
res = []
for sec in (11, 37):
    pts = [p for p in json.load(open(f'normal_s{sec}.json')) if p['used']]
    for p in (pts[0], pts[len(pts) // 2], pts[-1]):
        tt = Time(p['t'] + 2457000, format='jd', scale='tdb').utc.strftime('%Y-%m-%d_%H:%M:%S')
        for kind in ('a', 'c'):
            q = {'sb-kind': kind, 'mpc-code': '500', 'obs-time': tt, 'fov-ra-center': hms(p['ra']), 'fov-dec-center': dms(p['dec']), 'fov-ra-hwidth': '0.5', 'fov-dec-hwidth': '0.5', 'two-pass': 'true', 'suppress-first-pass': 'true'}
            for trial in range(3):
                try:
                    r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=q, headers=UA, timeout=300); j = r.json(); break
                except Exception as e: j = {'error': repr(e)}; time.sleep(3)
            rows = j.get('data_second_pass', [])
            near = []
            for row in rows:
                try: dn = float(row[5])
                except Exception: continue
                near.append((dn, row[0], row[6], row[7], row[8]))
            near.sort()
            res.append(dict(sector=sec, t=p['t'], utc=tt, kind=kind, n=len(rows), nearest=near[:5], err=j.get('error') or j.get('message')))
            print(sec, tt, kind, 'n in 1 deg box', len(rows), 'nearest (arcsec, name, V, rates)', near[:3], j.get('error') or j.get('message') or '', flush=True)
out['sb_ident'] = res
# (b) SBDB query
flds = 'full_name,kind,e,a,q,i,om,w,tp,epoch,first_obs,last_obs'
cons = json.dumps({"OR": ["i|RG|135|165", "q|GT|8"]})
r = requests.get('https://ssd-api.jpl.nasa.gov/sbdb_query.api', params={'fields': flds, 'sb-cdata': cons, 'full-prec': 'true'}, headers=UA, timeout=600); j = r.json()
rows = j.get('data', []); print('SBDB bodies with i 135-165 or q > 8:', len(rows), j.get('message', ''))
def fl(v):
    try: return float(v)
    except Exception: return np.nan
T = np.array([[fl(x) for x in row[2:8]] for row in rows]) if rows else np.zeros((0, 6))
names = [row[0].strip() for row in rows]
di = np.abs(T[:, 3] - hb['i']); dq = np.abs(T[:, 2] - hb['q']); dom = np.abs((T[:, 4] - hb['node'] + 180) % 360 - 180); dw = np.abs((T[:, 5] - hb['peri'] + 180) % 360 - 180)
score = np.hypot(np.hypot(di / 5, dq / 3), np.hypot(dom / 20, dw / 30)); order = np.argsort(np.nan_to_num(score, nan=99))
print('my elements: q', hb['q'], 'e', hb['e'], 'i', hb['i'], 'node', hb['node'], 'peri', hb['peri'])
retro = int(((T[:, 3] >= 135) & (T[:, 3] <= 165)).sum()); far = int((T[:, 2] > 8).sum()); both = int(((T[:, 3] >= 135) & (T[:, 3] <= 165) & (T[:, 2] > 8)).sum())
print('counts: i 135-165:', retro, ' q > 8:', far, ' both:', both)
out['sbdb'] = dict(n=len(rows), retro=retro, far=far, both=both, closest=[dict(name=names[k], e=T[k, 0], q=T[k, 2], i=T[k, 3], node=T[k, 4], peri=T[k, 5], score=float(score[k])) for k in order[:15]])
for k in order[:15]: print('  ', names[k], 'e', T[k, 0], 'q', round(T[k, 2], 2), 'i', round(T[k, 3], 2), 'node', round(T[k, 4], 1), 'peri', round(T[k, 5], 1), 'score', round(float(score[k]), 2))
print('all with i 135-165 AND q > 8:')
for k in np.where((T[:, 3] >= 135) & (T[:, 3] <= 165) & (T[:, 2] > 8))[0]: print('  ', names[k], 'e', T[k, 0], 'q', round(T[k, 2], 2), 'i', round(T[k, 3], 2), 'node', round(T[k, 4], 1), 'peri', round(T[k, 5], 1))
out['sbdb']['retro_and_far'] = [dict(name=names[k], e=T[k, 0], q=T[k, 2], i=T[k, 3], node=T[k, 4], peri=T[k, 5]) for k in np.where((T[:, 3] >= 135) & (T[:, 3] <= 165) & (T[:, 2] > 8))[0]]
json.dump(out, open('known.json', 'w'), indent=1)
