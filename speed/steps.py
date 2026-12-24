"""Table of one run log (lines start with the epoch second) joined with the monitor file: seconds, CPU share, disk wait, MB/s.  python -m speed.steps LOG MON"""
import re, sys, numpy as np
M = np.genfromtxt(sys.argv[2], delimiter=',', invalid_raise=False); ev = []; mode = 'fast'
for l in open(sys.argv[1]):
    m = re.match(r'(START|END) (.*) (\d{10})$', l.strip())
    if m: ev.append((int(m[3]), m[1] + ' ' + m[2])); mode = 'fast'; continue
    m = re.match(r'(\d{10}) (.*)', l)
    if not m: continue
    t, s = int(m[1]), m[2]
    if s.startswith('loaded'): ev.append((t, 'load'))
    elif 'known asteroids masked' in s: ev.append((t, 'known list' if mode == 'fast' else 'between')); mode = 'x'
    elif re.match(r'clean \w+ row 1920', s): ev.append((t, s.split()[1] + ' clean'))
    elif re.search(r'tiles 64/64', s): ev.append((t, s.split()[2] + ' search')); fl = s.split()[2]
    elif s.startswith('FIELD'): ev.append((t, fl + ' depth, report, pictures'))
for a, b in zip(ev, ev[1:]):
    if b[1].startswith('START'): continue
    k = (M[:, 0] > a[0]) & (M[:, 0] <= b[0]); q = M[k][:, 1:6]; print(f'{b[1]:34s} {b[0]-a[0]:5d} s ' + ('cpu %.2f diskwait %.2f net %3.0f disk %3.0f MB/s mem %.1f GB' % tuple(q.mean(0)) if k.any() else ''))
print('total', ev[-1][0] - ev[0][0])
