"""Worker N: sky position, rate and direction of every forward peak with z >= ZMIN that passes the cuts.  Writes results/part-*/peaks_n.csv
usage (from the code worktree): python /path/tools/n/sky.py [ZMIN]      needs data/small/<field>/meta.json"""
import csv, json, sys, numpy as np
from pathlib import Path
sys.path.insert(0, '.')
from search import geom, load, known
from search.load import get_wcs
R = Path(__file__).resolve().parents[2]; zmin = float(sys.argv[1]) if len(sys.argv) > 1 else 7.0
C = [tuple(map(int, r[:3])) for r in list(csv.reader(open(R / 'CLAIMS-N.csv')))[1:]]; out = []
for k in C:
    n = f's{k[0]:04}_{k[1]}_{k[2]}'; m = Path('data/small') / n / 'meta.json'
    if not m.exists(): continue
    w = get_wcs(json.load(open(m)))
    for p in ('part-c', 'part-b', 'part-a', 'part-epoch2'):
        for mode, s in (('fast', ''), ('slow', '_slow')):
            f = R / 'results' / p / (n + s + '.json')
            if not f.exists(): continue
            r = json.load(open(f))
            for h in r['peaks']['fwd']:
                if h['z'] < zmin or not h['good']: continue
                x, y = h['x'], h['y']; a = w.all_pix2world([[x - h['vx'] / 2, y - h['vy'] / 2], [x, y], [x + h['vx'] / 2, y + h['vy'] / 2]], 0)
                ra, de = a[:, 0], a[:, 1]; dx = (ra[2] - ra[0]) * np.cos(np.radians(de[1])) * 3600; dy = (de[2] - de[0]) * 3600
                out.append([n, mode, round(x, 1), round(y, 1), round(h['z'], 1), round(r['tref'], 3), f'{ra[1]:.4f}', f'{de[1]:.4f}', round(float(np.hypot(dx, dy)), 1), round(float(np.degrees(np.arctan2(dx, dy))) % 360, 1), round(h['delta'], 1), round(h.get('vet', {}).get('V', 0), 1), ' '.join(q['name'] for q in h.get('known', []))])
c = csv.writer(open(R / 'results' / 'part-c' / 'peaks_n.csv', 'w')); c.writerow('field range x y z btjd_mid ra dec arcsec_per_day pa delta_au V known_py'.split()); c.writerows(out)
for o in out: print(*o)
