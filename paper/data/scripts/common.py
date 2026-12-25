"""Read per-field result files of the survey straight from git (read only). No checkout, nothing written to the repo.

The order of branches, the name filter and "first file of a (sector, cam, ccd, mode) wins" follow
origin/lead:search/collect.py, files(); HEAD there is origin/lead here.  part-p (survey-p) is added as its own group."""
import subprocess, json, pickle, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
CACHE = Path(tempfile.gettempdir()) / 'tess_paper_cache'; CACHE.mkdir(exist_ok=True)
OUT = Path(__file__).resolve().parents[1]
PARTS = ('part-a', 'part-b', 'part-c', 'part-d', 'part-e', 'part-h', 'part-j', 'part-m', 'part-n', 'part-gates', 'part-epoch2')
BRANCHES = ['origin/lead'] + ['origin/survey-' + c for c in 'bcdehjmn']


def git(*a):
    p = subprocess.run(['git', '--no-optional-locks', *a], capture_output=True, cwd=REPO)
    if p.returncode: raise RuntimeError(p.stderr.decode('utf8', 'replace'))
    return p.stdout.decode('utf8', 'replace')


def ls(branch, *paths): return git('ls-tree', '-r', '--name-only', branch, *paths).splitlines()


def load(refresh=False):
    """List of dicts: group (survey, epoch2, gates, survey-p), branch, path, r (the JSON); also all duplicates that were passed over."""
    c = CACHE / 'recs.pkl'
    if c.exists() and not refresh: return pickle.load(open(c, 'rb'))
    recs, dup, seenf, seen = [], [], set(), {}
    for b in BRANCHES:
        for f in ls(b, 'results'):
            p = Path(f)
            if not (p.parent.name in PARTS and p.name[:2] == 's0' and p.suffix == '.json' and 'known' not in p.name): continue
            if f in seenf: continue
            r = json.loads(git('show', f'{b}:{f}'))
            if 'count' not in r: continue
            seenf.add(f); k = (r['sector'], r['cam'], r['ccd'], r['mode']); g = 'epoch2' if 'epoch2' in f else 'gates' if 'gates' in f else 'survey'
            q = dict(key=k, group=g, branch=b, path=f, r=r)
            if k in seen: dup.append(q); continue
            seen[k] = q; recs.append(q)
    for f in ls('origin/survey-p', 'results/part-p'):
        p = Path(f)
        if p.name[:2] != 's0' or p.suffix != '.json' or 'known' in p.name: continue
        r = json.loads(git('show', f'origin/survey-p:{f}'))
        if 'count' in r: recs.append(dict(key=(r['sector'], r['cam'], r['ccd'], r['mode']), group='survey-p', branch='origin/survey-p', path=f, r=r))
    pickle.dump((recs, dup), open(c, 'wb')); return recs, dup


if __name__ == '__main__':
    import collections
    recs, dup = load(refresh='refresh' in sys.argv)
    print(collections.Counter((q['group'], q['key'][3]) for q in recs)); print('passed over:', len(dup))
    for q in dup: print('  dup', q['group'], q['branch'], q['path'])
