"""python survey-p/summary.py  -> survey-p/COUNTS.md and survey-p/peaks.csv from results/part-p (every finished field).
Counts forward and reversed, depth, new area (grid of 48 x 48 points against done_fields.json and the fields finished here before it)."""
import json, csv, re, sys, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); P = ROOT / 'survey-p'; R = ROOT / 'results/part-p'
from search.known import field, wcs_of, sky2pix, sky2unit
from astropy.coordinates import SkyCoord
K = dict(fast=7.79, slow=8.25)           # results/checks/depth_by_field.py: V50 = 20.5 + 2.5 log10(median S/N / K)
dk = [tuple(map(int, k.split('_'))) for k in json.load(open(P / 'done_fields.json'))]; W = {}
def w(j): return W.setdefault(j, None) or W.__setitem__(j, wcs_of(field(*j))) or W[j]
g = (np.arange(48) + .5) * 2048 / 48; gx, gy = [q.ravel() for q in np.meshgrid(g, g)]
claims = [tuple(int(r[c]) for c in ('sector', 'cam', 'ccd')) for r in csv.DictReader(open(P / 'CLAIMS.csv'))]; seen = list(dk); T = []; PK = []; tot = 0
name = lambda j: 's%04d_%d_%d' % j
cen = lambda j: sky2unit(*w(j).all_pix2world(1023.5, 1023.5, 0))
for j in claims:
    f = {m: R / f"{name(j)}{'' if m == 'fast' else '_slow'}.json" for m in ('fast', 'slow')}
    if not any(q.exists() for q in f.values()): continue
    sky = w(j).all_pix2world(gx, gy, 0); m = np.zeros(len(gx), bool); n = cen(j)
    for k in seen:
        if cen(k) @ n > np.cos(np.deg2rad(18)): x, y = sky2pix(w(k), *sky); m |= (x > 0) & (x < 2048) & (y > 0) & (y < 2048)
    s = SkyCoord(*w(j).all_pix2world([924, 1124, 1024, 1024], [1024, 1024, 924, 1124], 0), unit='deg'); area = (s[0].separation(s[1]).deg * 10.24) * (s[2].separation(s[3]).deg * 10.24); new = area * (1 - m.mean()); tot += new; seen.append(j)
    for mode, q in f.items():
        if not q.exists(): continue
        r = json.load(open(q)); sn = r['depth'].get('sn'); v = 20.5 + 2.5 * np.log10(sn[2] / K[mode]) if sn else np.nan
        desk = P / 'known' / f'{name(j)}.csv'; cls = {}
        if desk.exists():
            for d in csv.DictReader(open(desk)): cls.setdefault(d.get('range'), []).append((float(d['x']), float(d['y']), d))
        good = [h for h in r['peaks']['fwd'] if h['good'] and h['z'] >= 7.5]
        for h in good:
            d = next((q for a, b, q in cls.get(mode, []) if abs(a - h['x']) < .2 and abs(b - h['y']) < .2), {}); PK.append(dict(field=name(j), mode=mode, x=round(h['x'], 1), y=round(h['y'], 1), vx=round(h['vx'], 2), vy=round(h['vy'], 2), speed=round(float(np.hypot(h['vx'], h['vy'])), 1), z=round(h['z'], 1), dist=round(h['delta'], 1), V=round(h.get('vet', {}).get('V', np.nan), 1), known='; '.join(q['name'] for q in h.get('known', [])), cls=d.get('class', ''), by=d.get('by', ''), ra=d.get('ra', ''), dec=d.get('dec', ''), btjd=d.get('btjd', '')))
        c = r['count']; vv = lambda n, lo, hi: sum(1 for h in r['peaks'][n] if h['good'] and h['z'] >= 7.5 and lo <= np.hypot(h['vx'], h['vy']) < hi)
        T.append(f"| S{j[0]} {j[1]}-{j[2]} {mode} | {new:.0f} | {c['fwd']['6.5']} / {c['rev']['6.5']} | {c['fwd']['7']} / {c['rev']['7']} | **{c['fwd']['7.5']} / {c['rev']['7.5']}** | {vv('fwd', 14, 99)} / {vv('rev', 14, 99)} | {sum(bool(h.get('known')) for h in good)} | {v:.2f} |")
txt = "| Field | New sky, sq deg | z 6.5, fwd / rev | z 7, fwd / rev | z 7.5, fwd / rev | of these 14 px/day and more | matched by the pipeline | half found at V (estimate) |\n|---|---|---|---|---|---|---|---|\n" + '\n'.join(T) + f"\n\nNew sky so far: {tot:.0f} square degrees.\n"
(P / 'COUNTS.md').write_text(txt); print(txt)
if PK:
    with open(P / 'peaks.csv', 'w', newline='') as h: q = csv.DictWriter(h, PK[0].keys()); q.writeheader(); q.writerows(PK)
