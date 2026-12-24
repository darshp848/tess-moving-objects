"""Image lists along the paths. cadc: CADC TAP, month by month. ps1: Pan-STARRS warp file names. catch: Bok and Mt Lemmon at monthly places."""
import csv, io, json, sys, time, urllib.parse, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[2]; P = {o: list(csv.DictReader(open(R / f'link/work/{o}_path.csv'))) for o in ('A14', 'A11')}
def get(u, data=None, n=4):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, data=data, headers={'User-Agent': 'python-client'}), timeout=60).read().decode()
        except Exception as e: err = e; time.sleep(3 * 2 ** k)
    return 'ERROR ' + str(err)
def cadc(a):
    o, ym = a; q = [r for r in P[o] if r['utc'][:7] == ym]; ra, de = [np.array([float(r[k]) for r in q]) for k in ('ra', 'dec')]; c = np.cos(np.radians(de.mean())); rad = np.hypot((ra - ra.mean()) * c, de - de.mean()).max() + .05
    from astropy.time import Time
    t0, t1 = Time(q[0]['utc']).mjd, Time(q[-1]['utc']).mjd + 1
    s = f"select o.collection,o.observationID,o.instrument_name,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,o.target_name,p.dataRelease,p.productID,p.calibrationLevel,o.proposal_id from caom2.Observation o join caom2.Plane p on o.obsID=p.obsID where p.time_bounds_lower between {t0} and {t1} and intersects(circle('ICRS',{ra.mean():.4f},{de.mean():.4f},{rad:.3f}),p.position_bounds)=1"
    t = get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=s)).encode())
    if t.startswith('ERROR') or not t.lstrip().lower().startswith('collection'): return [dict(obj=o, month=ym, error=t[:200])]
    return [dict(obj=o, **r) for r in csv.DictReader(io.StringIO(t))]
def ps1(a):
    o, r = a; t = get(f"https://ps1images.stsci.edu/cgi-bin/ps1filenames.py?ra={r['ra']}&dec={r['dec']}&type=warp"); L = t.splitlines(); out = []
    if t.startswith('ERROR') or not L: return [dict(obj=o, utc=r['utc'], error=t[:200])]
    h = L[0].split(); from astropy.time import Time; m = Time(r['utc']).mjd
    for l in L[1:]:
        q = dict(zip(h, l.split())); 
        if abs(float(q['mjd']) - m) < 2.0: out.append(dict(q, obj=o, utc=r['utc'], pra=r['ra'], pdec=r['dec']))
    return out
def catch(a):
    o, r, src = a; out = []; j = get(f"https://catch-api.astro.umd.edu/fixed?ra={r['ra']}&dec={r['dec']}&sources={src}&radius=3&start_date={r['lo']}&stop_date={r['hi']}")
    try: d = json.loads(j)
    except Exception: return [dict(obj=o, utc=r['utc'], error=j[:200])]
    return [dict(obj=o, at=r['utc'], **{k: v for k, v in q.items() if k in ('product_id', 'mjd_start', 'mjd_stop', 'exposure', 'filter', 'archive_url', 'cutout_url', 'maglimit', 'seeing', 'date')}) for q in d.get('data', [])]
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'cadc': jobs = [(o, ym) for o in P for ym in sorted({r['utc'][:7] for r in P[o]})]; f = cadc
    if w == 'ps1': jobs = [(o, r) for o in P for r in P[o] if '2010-02' < r['utc'] < '2015-03' and int(r['utc'][8:]) % 3 == 1 and r['utc'][5:7] in ('06', '07', '08', '09', '10', '11', '12', '01', '02', '03', '04')]; f = ps1
    if w in ('bok', 'ps1c', 'g96'):
        from astropy.time import Time; jobs = []; src, a, b, st = dict(bok=('catalina_bokneosurvey', '2025-01-10', '2026-12-24', 4), ps1c=('ps1dr2', '2010-01-01', '2015-03-10', 5), g96=('catalina_lemmon', '2019-11-20', '2026-10-30', 5))[w]
        for o in P:
            q = [r for r in P[o] if a <= r['utc'] <= b][::st]
            for r in q: m = Time(r['utc']); jobs.append((o, dict(r, lo=(m - st / 2).iso[:10], hi=(m + st / 2).iso[:10]), src))
        f = catch
    with ThreadPoolExecutor(6) as ex: out = [q for r in ex.map(f, jobs) for q in r]
    json.dump(out, open(f'/tmp/w/q/{w}.json', 'w'), indent=0); print(w, len(jobs), 'queries', len(out), 'rows', sum('error' in q for q in out), 'errors', [q for q in out if 'error' in q][:2])
