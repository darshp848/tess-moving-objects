"""Chance pairs: number of links in each committed round of origin/linker:LINKS.md and the null counts ("desk" column) at the weakest link."""
import re
from common import *
for l in git('log', '--format=%h %ad', '--date=iso', 'origin/linker', '--', 'LINKS.md').splitlines():
    h, d = l.split(' ', 1); t = git('show', f'{h}:LINKS.md'); L = t.splitlines()
    head = [x for x in L if x.startswith('# ')][:1]; st = [x[:260] for x in L if x.startswith('**State')]
    sec = None; n = {}; nul = {}
    for i, x in enumerate(L, 1):
        if x.startswith('## '): sec = x[3:]
        if re.match(r'\| s\d+-', x):
            c = [q.strip() for q in x.strip('|').split('|')]; n.setdefault(sec, []).append(c)
    print('==', h, d, head, st)
    for s, R in n.items():
        v = {}
        for c in R:
            for q in c:
                m = re.fullmatch(r'([\d.]+) / ([\d.]+) / ([\d.]+)', q)
                if m: v.setdefault('desk', []).append(tuple(map(float, m.groups())))
        w = v.get('desk'); print('  ', s, '| rows', len(R), '| largest null counts (a)/(a2)/(b)', tuple(max(q[i] for q in w) for i in range(3)) if w else None, '| verdicts', {k: sum(k in c[-1] for c in R) for k in ('linked candidate', 'possible link')})
    for i, x in enumerate(L, 1):
        if re.search(r'null (lists|links)|by chance|chance rate|reversed lists', x) and not x.startswith('| s'): print('    line', i, x[:420])
