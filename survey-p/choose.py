"""Overlap of every CCD of Sectors 42 to 46 with all sky already searched, and the field order of FIELD-RULE.md.

python survey-p/choose.py done     -> survey-p/done_fields.json   (every finished field on any branch, from git)
python survey-p/choose.py          -> survey-p/FIELDS-P.csv       (needs fields_42_46.csv, the FIELDS_ALL.csv that `python -m search.fields 42 46` writes)
"""
import sys, re, csv, json, subprocess, numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); P = ROOT / 'survey-p'
G = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True, cwd=ROOT).stdout


def done():
    D = {}
    for b in G('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin').split():
        if b.endswith('HEAD') or b.endswith('survey-p'): continue
        for f in G('ls-tree', '-r', '--name-only', b, 'results').split():
            m = re.fullmatch(r'results/part-[a-z0-9-]+/(?:epoch2/)?s(\d{4})_(\d)_(\d)(_slow)?\.json', f)
            if m: D.setdefault('_'.join(str(int(v)) for v in m.groups()[:3]), set()).add('slow' if m[4] else 'fast')
    json.dump({k: sorted(v) for k, v in sorted(D.items())}, open(P / 'done_fields.json', 'w'), indent=0); print(len(D), 'finished fields')


def outline(s, c, k):
    """Corner directions (unit vectors) of a CCD and its WCS, from the frame header nearest to mid-sector."""
    from search.known import field, wcs_of
    w = wcs_of(field(s, c, k)); return w


def main():
    from search.known import sky2unit, sky2pix
    D = json.load(open(P / 'done_fields.json')); T = [r for r in csv.DictReader(open(P / 'fields_42_46.csv')) if 42 <= int(r['sector']) <= 46]
    key = lambda r: tuple(int(r[k]) for k in ('sector', 'cam', 'ccd')); dk = [tuple(map(int, k.split('_'))) for k in D]
    with ThreadPoolExecutor(3) as p: W = dict(zip({*dk, *map(key, T)}, p.map(lambda j: outline(*j), {*dk, *map(key, T)})))
    g = np.linspace(20, 2027, 24); gx, gy = [a.ravel() for a in np.meshgrid(g, g)]
    S = {j: np.array(w.all_pix2world(gx, gy, 0)) for j, w in W.items()}; U = {j: sky2unit(*s) for j, s in S.items()}; C = {j: (u if u.shape[0] == 3 else u.T).mean(1) for j, u in U.items()}
    def cover(a, b):
        ca, cb = C[a], C[b]
        if ca @ cb / np.linalg.norm(ca) / np.linalg.norm(cb) < np.cos(np.deg2rad(20)): return np.zeros(len(gx), bool)
        x, y = sky2pix(W[b], *S[a]); return (x > 0) & (x < 2047) & (y > 0) & (y < 2047)
    rows = []
    for r in T:
        j = key(r); own = j in dk; m = np.zeros(len(gx), bool)
        for k in dk: m |= cover(j, k)
        r['searched'] = round(float(m.mean()), 2); r['own'] = own; r['_m'] = m; rows.append(r)
    f = lambda r, k: float(r[k]); print('sector cam ccd | lon lat gal elong stars frames | mb_min mb_max retro10 | known mb/hil/troj/far | searched')
    for r in rows: print(*key(r), '|', r['ecl_lon'], r['ecl_lat'], r['gal_lat'], r['elong'], r['star_dens_G15'], r['n_ffic'], '|', r['mb_min'], r['mb_max'], r['retro_10'], '|', r['known_mb'], r['known_hilda'], r['known_trojan'], r['known_far'], '|', r['searched'])
    return rows, cover, key


if __name__ == '__main__': done() if 'done' in sys.argv else main()
