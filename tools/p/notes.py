"""What the field owners wrote about a peak: lines of the STATUS files and peak tables of all branches that hold its field and its x, y."""
import re
from lite import git, branches
_T = None
BAD = re.compile(r'artefact|artifact|residue|dropped|drop them|probably a false alarm|near(?:ly)? certain(?:ly)? false', re.I); KNOWN = re.compile(r'\bMATCH\b|\bREPORTED\b|ALREADY KNOWN|already reported|Probably \d{4} [A-Z]{2}\d+', 0); NOT = re.compile(r'not a match|no match|matches nothing', re.I)


def lines():
    global _T
    if _T is None:
        _T = []; seen = set()
        for b in branches():
            for l in git('ls-tree', '-r', b).splitlines():
                sha, f = l.split()[2], l.split('\t')[1]
                if sha in seen or not re.search(r'(^STATUS-|^SURVEY-|^SUMMARY-|^KNOWN\.csv$|results/part-\w+/peaks\w*\.csv$)', f): continue
                seen.add(sha)
                for t in git('cat-file', '-p', sha).splitlines():
                    if not (t.startswith('|') or f.endswith('.csv')): continue        # table rows only: running text often names several peaks
                    n = [float(q) for q in re.findall(r'(?<![\d.])-?\d+\.\d+', t)]
                    if len(n) > 1: _T.append((t, n, b))
    return _T


def about(p):
    """(kind, text): kind is 'known', 'bad' or ''."""
    s, c, k = map(int, re.findall(r'\d+', p['key'][0])); pat = re.compile(rf'(?<!\d)[sS]?0*{s}[ ,_]+{c}[-,_]{k}(?!\d)'); out = []
    for t, n, b in lines():
        if any(abs(a - p['x']) < .6 and abs(d - p['y']) < .6 for a, d in zip(n, n[1:])) and pat.search(t): out.append(t)
    txt = ' // '.join(out); kind = 'known' if KNOWN.search(NOT.sub('', txt)) else 'bad' if BAD.search(txt) else ''
    if kind == 'known' and re.search(r',weak,', txt) and not re.search(r'\bMATCH\b|ALREADY KNOWN|,match,', txt): kind = ''        # session K calls it a weak match only
    return kind, txt


def states():
    import csv; from lite import R
    return [r for r in csv.DictReader(open(R / 'tools/p/states.csv')) if r['state'].startswith('known')]


def label(P):
    """Adds note, kind; a peak that the owner matched to a known or reported object gets its `known` name from the note."""
    K = states()
    for p in P:
        if p['dir'] == 'fwd':
            for r in K:
                if (r['field'], r['range']) == tuple(p['key']) and abs(float(r['x']) - p['x']) < 1.5 and abs(float(r['y']) - p['y']) < 1.5: p['known'] = p['known'] or re.sub(r'^known[^:]*:\s*|\s*[=(].*$', '', r['state'])
            p['kind'], p['note'] = about(p)
            if p['kind'] == 'known' and not p['known']: m = re.search(r'(?:MATCH|REPORTED|ALREADY KNOWN:?|Probably)\s+([^,;|"/]{3,40})', p['note']); p['known'] = m[1].strip() if m else 'see owner\'s note'
