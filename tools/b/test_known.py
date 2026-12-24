"""Test on known objects: list exposures, take cutouts at the JPL position, measure and stack.
usage: test_known.py NAME ARCHIVE N OUTDIR [FILTERS]   (N cutouts spread over the list)"""
import sys, json, os, concurrent.futures as cf, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archives import exposures_known, fetch
name, arch, N, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; flt = sys.argv[5].split(',') if len(sys.argv) > 5 else None
os.makedirs(out, exist_ok=True)
span = dict(ps1=(55000, 57100), ztf=(58200, 60900), decam=(56200, 60900), skymapper=(56700, 59500))[arch]
rows = [x for x in exposures_known(name, *span) if x['archive'] == arch]; tot = len(rows)
if flt: rows = [x for x in rows if x['filt'] in flt]
if arch == 'decam': rows = [x for x in rows if x['image'].startswith('c4d_')]
pick = [rows[i] for i in np.unique(np.linspace(0, len(rows) - 1, min(N, len(rows))).astype(int))] if rows else []
with cf.ThreadPoolExecutor(4) as ex: r = list(ex.map(lambda x: fetch(x, 40), pick))
ok = [x for x in r if 'sn' in x and np.isfinite(x['sn'])]; sn = np.array([x['sn'] for x in ok])
print(f'{name} {arch}: {tot} exposures listed, {len(rows)} after filter, {len(pick)} tried, {len(ok)} measured; JPL V {np.nanmedian([x["V"] for x in pick]) if pick else 0:.1f}')
if ok: print('  S/N at JPL position:', np.round(np.sort(sn)[::-1], 1), 'combined', round(float(sn.sum() / len(sn) ** .5), 1), 'over 5:', int((sn > 5).sum()))
if ok:
    c = np.array([v for x in ok for v in x['ctrl'] if np.isfinite(v)]); m = np.array([np.median(x['ctrl']) for x in ok if x['ctrl']])
    print(f'  control 8" away: {len(c)} places, {int((c > 5).sum())} over 5 (stars), combined median {m[np.isfinite(m)].sum() / max(1, np.isfinite(m).sum()) ** .5:.1f}')
print('  mags', [(x['filt'][:4], round(x['mag'], 1)) for x in ok if x.get('mag') and x['sn'] > 5][:12])
for e in sorted({x['error'] for x in r if 'error' in x}): print('  error x%d:' % sum(x.get('error') == e for x in r), e)
json.dump(r, open(f'{out}/{name.replace(" ", "_")}_{arch}.json', 'w'), indent=0)
