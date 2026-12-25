"""Image lists along the daily paths of the objects. usage: lists.py cadc|eso|ps1 OBJ ..."""
import csv, io, json, sys, time, urllib.parse, urllib.request, numpy as np, pred
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
P = {}
def path(o):
    if o not in P: P[o] = list(csv.DictReader(open(pred.R / f'work/{o}_path.csv')))
    return P[o]
def get(u, data=None, n=4, t=90):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, data=data, headers={'User-Agent': 'python-client'}), timeout=t).read().decode()
        except Exception as e: err = e; time.sleep(4 * 2 ** k)
    return 'ERROR ' + str(err)
def tap(url, q, first):
    t = get(url, urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', MAXREC=100000, QUERY=q)).encode()); return [dict(error=t[:300])] if t.startswith('ERROR') or first not in t[:400].lower() else list(csv.DictReader(io.StringIO(t)))
def month(o, ym):
    q = [r for r in path(o) if r['utc'][:7] == ym]; ra, de = [np.array([float(r[k]) for r in q]) for k in ('ra', 'dec')]; c = np.cos(np.radians(de.mean())); return ra.mean(), de.mean(), np.hypot((ra - ra.mean()) * c, de - de.mean()).max() + .05, Time(q[0]['utc']).mjd, Time(q[-1]['utc']).mjd + 1
def cadc(a):
    o, ym = a; ra, de, rad, t0, t1 = month(o, ym); c = np.cos(np.radians(de))
    s = f"select o.collection,o.observationID,o.instrument_name,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,o.target_name,p.dataRelease,p.productID,p.calibrationLevel,o.proposal_id,p.publisherID from caom2.Observation o join caom2.Plane p on o.obsID=p.obsID where p.time_bounds_lower between {t0} and {t1} and o.collection not in ('TESS','JCMT','VLASS','DRAO','APASS','NEOSSAT') and intersects(circle('ICRS',{ra:.4f},{de:.4f},{rad:.3f}),p.position_bounds)=1"
    return [dict(obj=o, month=ym, **r) for r in tap('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', s, 'collection')]
def eso(a):

    o, ym = a; ra, de, rad, t0, t1 = month(o, ym); c = np.cos(np.radians(de))
    s = f"select dp_id,instrument,ra,dec,mjd_obs,exposure,filter_path,object,prog_id,release_date,dp_cat,dp_type,telescope from dbo.raw where mjd_obs between {t0} and {t1} and dp_cat='SCIENCE' and instrument in ('OMEGACAM','WFI','VIRCAM','FORS1','FORS2','EFOSC','VIMOS','HAWKI') and dec between {de-rad-.75:.3f} and {de+rad+.75:.3f} and ra between {ra-(rad+.75)/c:.3f} and {ra+(rad+.75)/c:.3f}"
    return [dict(obj=o, month=ym, **r) for r in tap('https://archive.eso.org/tap_obs/sync', s, 'dp_id')]
def ps1(a):
    o, r = a; t = get(f"https://ps1images.stsci.edu/cgi-bin/ps1filenames.py?ra={r['ra']}&dec={r['dec']}&type=warp"); L = t.splitlines(); out = []
    if t.startswith('ERROR') or not L: return [dict(obj=o, utc=r['utc'], error=t[:200])]
    h = L[0].split(); m = Time(r['utc']).mjd
    for l in L[1:]:
        q = dict(zip(h, l.split()))
        if abs(float(q['mjd']) - m) < 2.0: out.append(dict(q, obj=o, utc=r['utc']))
    return out
if __name__ == '__main__':
    w, objs = sys.argv[1], sys.argv[2:]
    if w == 'ps1': jobs = [(o, r) for o in objs for i, r in enumerate(path(o)) if '2009-06' < r['utc'] < '2015-03' and i % 3 == 0]
    else: jobs = [(o, ym) for o in objs for ym in sorted({r['utc'][:7] for r in path(o)})]
    with ThreadPoolExecutor(6) as ex: out = [q for r in ex.map(dict(cadc=cadc, eso=eso, ps1=ps1)[w], jobs) for q in r]
    f = f"/tmp/w/q/{w}_{'_'.join(objs)}.json"; json.dump(out, open(f, 'w'), indent=0); print(w, objs, len(jobs), 'queries', len(out), 'rows', sum('error' in q for q in out), 'errors', [q for q in out if 'error' in q][:2])
