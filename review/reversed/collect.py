"""Collect every finished field from the exported branch files and build table.csv and peaks.json.

  python review/reversed/collect.py /home/user/work-r/reversed/json

The JSON files were exported read-only with `git show origin/<branch>:<path>` (see README). For each field and mode:
forward and reversed counts of peaks passing the cuts ("good") at z >= 7.5 and z >= 6.5, the number of forward peaks
matched to a known object, and the remainder.  A forward peak counts as known if search/known.py put a name on it
(`known` in the field JSON) or worker D's tool gives class MATCH, NEAR or REPORTED in *_known.json.
"""
import json, sys, csv, glob, re, numpy as np
from pathlib import Path
from astropy.coordinates import SkyCoord, get_sun
from astropy.time import Time
import astropy.units as u
SRC = Path(sys.argv[1]); HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent
FA = {(int(r['sector']), int(r['cam']), int(r['ccd'])): r for r in csv.DictReader(open(ROOT / 'FIELDS_ALL.csv'))}
FB = {(int(r['sector']), int(r['cam']), int(r['ccd'])): r for r in csv.DictReader(open(ROOT / 'FIELDS.csv'))}      # sectors 27+: approximate centres
ORDER = [('lead', 'part-gates'), ('lead', 'part-a'), ('lead', 'part-epoch2'), ('survey-b', 'part-b'), ('survey-c', 'part-c'), ('survey-d', 'part-d'), ('survey-e', 'part-c')]
STRONG = ('MATCH', 'NEAR', 'REPORTED')


if len(sys.argv) > 2:      # second argument 'all': every branch folder and every part folder found under SRC (written to table_all.csv, peaks_all.json)
    import os
    first = [o for o in ORDER if (SRC / o[0] / 'results' / o[1]).exists()]
    rest = sorted((b, p) for b in os.listdir(SRC) if (SRC / b / 'results').is_dir() for p in os.listdir(SRC / b / 'results') if p.startswith('part-') and p not in ('part-masktest', 'part-check'))
    ORDER = first + [o for o in rest if o not in first]
SUF = '_all' if len(sys.argv) > 2 else ''


def near(a, b): return abs(a['x'] - b['x']) < 3 and abs(a['y'] - b['y']) < 3


def load():
    out = {}
    for br, part in ORDER:
        for f in sorted(glob.glob(str(SRC / br / 'results' / part / 's0*_?_?*.json'))):
            m = re.match(r's(\d+)_(\d)_(\d)(_slow)?\.json$', Path(f).name)
            if not m: continue
            d = json.load(open(f)); key = (int(m[1]), int(m[2]), int(m[3]), d['mode'])
            if key in out: continue
            kf = Path(f[:-5] + '_known.json'); K = json.load(open(kf)) if kf.exists() else None
            for n in ('fwd', 'rev'):
                for h in d['peaks'][n]:
                    h['dtool'] = None
                    if K:
                        for p in K[n]:
                            if near(p, h): h['dtool'] = [dict(cls=o['cls'], name=o['name'], V=o.get('V')) for o in p['objects']] + [dict(cls='PLANET', name=str(q)) for q in p.get('planets', [])]
                    h['is_known'] = bool(h.get('known')) or any(o['cls'] in STRONG for o in (h['dtool'] or []))
                    h['cross'] = any(o['cls'] == 'CROSS' for o in (h['dtool'] or []))
            d['_src'] = f'{br}:{part}'; d['_dtool'] = K is not None; out[key] = d
    return out


def main():
    F = load(); rows = []; P = []
    for (sec, cam, ccd, mode), d in sorted(F.items()):
        a = FA.get((sec, cam, ccd)); t = Time(d['tref'] + 2457000, format='jd', scale='tdb')
        a = a or FB.get((sec, cam, ccd)); c = SkyCoord(float(a['ra']) * u.deg, float(a['dec']) * u.deg) if a else None
        r = dict(field=f's{sec:04}_{cam}_{ccd}', mode=mode, src=d['_src'], dtool=int(d['_dtool']))
        if c is not None:
            e = c.geocentrictrueecliptic; s = get_sun(t).geocentrictrueecliptic      # dlon_opp: field longitude minus the anti-solar longitude at mid-sector
            r.update(ecl_lat=round(e.lat.deg, 1), ecl_lon=round(e.lon.deg, 1), elong=round(c.separation(SkyCoord(get_sun(t).ra, get_sun(t).dec)).deg, 1),
                     dlon_opp=round(((e.lon.deg - s.lon.deg - 180 + 180) % 360) - 180, 1), gal_lat=round(c.galactic.b.deg, 1))
        for thr in (7.5, 6.5):
            for n in ('fwd', 'rev'):
                H = [h for h in d['peaks'][n] if h['z'] >= thr]; g = [h for h in H if h['good']]
                r[f'{n}_raw_{thr}'] = len(H); r[f'{n}_good_{thr}'] = len(g)
                if n == 'fwd':
                    r[f'fwd_known_{thr}'] = sum(h['is_known'] for h in g); r[f'fwd_unexpl_{thr}'] = sum(not h['is_known'] for h in g)
                    r[f'fwd_raw_unexpl_{thr}'] = sum(not h['is_known'] for h in H)
                else: r[f'rev_cross_{thr}'] = sum(h['cross'] for h in g)
        r['count_json_fwd_7.5'] = d['count']['fwd']['7.5']; r['count_json_rev_7.5'] = d['count']['rev']['7.5']
        r['ntrack_equal'] = int(d['tiles']['fwd'] == d['tiles']['rev']); r['sn20.5'] = (d.get('depth') or {}).get('sn', [None] * 3)[2] if d.get('depth') else None
        rows.append(r)
        for n in ('fwd', 'rev'):
            for h in d['peaks'][n]:
                P.append(dict(field=r['field'], mode=mode, dir=n, **{k: h.get(k) for k in ('x', 'y', 'vx', 'vy', 'delta', 'va', 'vb', 'z', 'z0loc', 'rough', 'good', 'seg', 'segd', 'chi', 'dof', 'rest', 'nseg', 'npos', 'half', 'known', 'dtool', 'is_known', 'cross', 'vet', 'ends', 'tx', 'ty')},
                              ecl_lat=r.get('ecl_lat'), dlon_opp=r.get('dlon_opp'), tref=d['tref']))
    k = list(dict.fromkeys(q for r in rows for q in r))
    w = csv.DictWriter(open(HERE / f'table{SUF}.csv', 'w', newline=''), k); w.writeheader(); w.writerows(rows)
    json.dump(P, open(SRC.parent / f'peaks{SUF}.json', 'w'), default=float)
    print(len(rows), 'rows', len(P), 'peaks')


if __name__ == '__main__': main()
