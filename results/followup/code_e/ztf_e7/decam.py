"""Legacy Surveys (DR10) exposures at the places of the last ZTF orbit, then the rule for single images (search/followup.py dig).
The dr9-north list and some places answer HTTP 500; those are counted, not repeated."""
import sys, re, requests; from e7 import *; from astropy.time import Time
s_ = requests.Session()
for a in sys.argv[1:]:
    nm, k = a.split(':'); o = Path(W + 'run/' + nm); h, S = pickle.load(open(o / f'stage_{k}.pkl', 'rb')); C = f.Cloud(S, 300, -2600, 1900, h=8.); mj0 = C.T0 - 2400000.5; seen = {}; out = {}; n500 = 0; nd = 0
    for d in np.arange(-2500, 1800, 10.):
        ra, de, L, _ = C.middle(mj0 + d); key = round(ra, 1), round(de, 1)
        if L > 6: continue
        nd += 1
        if key not in seen:
            try: r = s_.get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer='ls-dr10'), timeout=(10, 30)); n500 += not r.ok; seen[key] = sorted(set(re.findall(r'/viewer/ccd/ls-dr10/([\w-]+)\.xhtml.*?(c4d_\d{6}_\d{6})', r.text))) if r.ok else []
            except requests.RequestException: n500 += 1; seen[key] = []
        for ccd, ref in seen[key]:
            t = Time(f'20{ref[4:6]}-{ref[6:8]}-{ref[8:10]}T{ref[11:13]}:{ref[13:15]}:{ref[15:17]}').mjd
            if abs(t - mj0 - d) <= 6: out[ref] = dict(archive='legacy', layer='ls-dr10', image=ref, ccd=ccd, mjd=t, day=t - mj0)
    L = sorted(out.values(), key=lambda r: r['mjd']); print(nm, 'dates', nd, 'places asked', len(seen), 'no answer', n500, 'exposures at some place', sum(map(len, seen.values())), 'of them near the right date', [(r['image'], round(r['day'])) for r in L], flush=True); (o / 'legacy.json').write_text(json.dumps(L))
    if L: (o / 'dig.json').write_text(json.dumps(f.dig(C, L, o / 'ccd'), default=float, indent=1))
