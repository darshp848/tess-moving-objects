"""LINKS.md, NEXT-FIELDS.md, BOXES.csv and results/part-linker/*.json from one round. python tools/p/publish.py RUN.json AHEAD.json"""
import csv, json, re, sys, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import lite, ahead, notes
R = json.load(open(sys.argv[1])); notes.label(R['peaks']); A = json.load(open(sys.argv[2])); W = lite.R; P = R['peaks']; N = R['shifts']; now = time.strftime('%H:%M', time.gmtime()); OUT = W / 'results/part-linker'; OUT.mkdir(parents=True, exist_ok=True)
L = [dict(r, ka=P[r['na']]['known'], kb=P[r['nb']]['known']) for r in R['links']]; L = [r for r in L if not r['noisy'] and max(r['za'], r['zb']) >= 7.]
rg = lambda i, j: '-'.join(sorted((P[i]['key'][1], P[j]['key'][1]))); norm = lambda q: re.sub(r'^\(\d+\)\s*|\s+V\s.*$|\s*=.*$', '', q or '').strip()
allreal = [r for r in L if r['kind'] == 'real']; good = [r for r in allreal if r['good']]; un = [r for r in good if not (r['ka'] or r['kb'])]; same = [r for r in good if r['ka'] and norm(r['ka']) == norm(r['kb'])]; lost = [r for r in allreal if not r['good'] and r['ka'] and norm(r['ka']) == norm(r['kb'])]; cross = [r for r in good if (r['ka'] or r['kb']) and norm(r['ka']) != norm(r['kb'])]
own = {(r['na'], r['nb']) for r in allreal}; rev = [r for r in L if r['kind'] == 'rev' and r['good']]; rsh = [r for r in L if r['kind'] == 'revshift']; sh = [r for r in L if r['kind'] == 'shift' and not (r['ka'] or r['kb']) and (r['na'], r['nb']) not in own]
import zlib
KEEP = .4; part = lambda r: r.get('ns') == 4 or zlib.crc32(f"{r['A']}{r['B']}{r['chi2']:.4f}".encode()) % 1000 < 1000 * KEEP        # a fixed random part of the shifted null links; N is reduced to match
sh = [r for r in sh if part(r)]; rsh = [r for r in rsh if part(r)]; N = N * KEEP
# pairs tried, by range, for the scaling of the reversed lists
by = defaultdict(Counter); st = defaultdict(Counter)
for i, p in enumerate(P):
    if not p['noisy'] and not p['known']: by[tuple(p['key']), p['dir']][p['key'][1]] += 1; st[tuple(p['key']), p['dir']][p['key'][1]] += p['z'] >= 7.
pairs = {'fwd': Counter(), 'rev': Counter()}
for i, t in R['tried'].items():
    p = P[int(i)]
    if p['noisy'] or p['known']: continue
    for k in t: pairs[p['dir']]['-'.join(sorted((p['key'][1], k[1])))] += sum((by if p['z'] >= 7. else st)[tuple(k), p['dir']].values())
scale = {k: pairs['fwd'][k] / max(pairs['rev'][k], 1) for k in pairs['fwd']}
desk1 = {'a': lambda c: sum(scale[rg(r['na'], r['nb'])] for r in rev if r['c1'] <= c), 'a2': lambda c: sum(scale[rg(r['na'], r['nb'])] for r in rsh if r['c1'] <= c) / N, 'b': lambda c: sum(r['c1'] <= c for r in sh) / N}
cf = lite.C / 'c2_v2.json'; C2 = json.load(open(cf)) if cf.exists() else {}; sha = {k: v['sha'][:8] for k, v in json.loads(lite.SNAP.read_text()).items()}; kk = lambda q: sha['|'.join(q)]
def world():
    import link_all as LA
    if not hasattr(world, 'L'): lite.PINNED = True; world.L, q = LA.load(); LA.setup(world.L, q); world.P = {t['id']: t for t in q if t['dir'] == 'fwd'}; world.Q = {(t['dir'], t['id']): t for t in q}; lite.PINNED = False
    return LA, world.L, world.P
def fine(r):
    """c1 again until 50 links are counted (at most 120,000 places and 1,500 fits), and its counting error; once per pair of lists."""
    k = f"{P[r['na']]['dir']} {r['A']} {kk(P[r['na']]['key'])} {kk(P[r['nb']]['key'])}"
    if k not in C2:
        LA, LL, PP = world(); import desk as D; g = LL[tuple(P[r['nb']]['key'])]; S = D.Src(world.Q[P[r['na']]['dir'], r['A']], {g.meta['sector']: g.pk0}); c, nl, nf = LA.chance1(S, g, np.random.default_rng(11), 120000, 800, 30); C2[k] = [c, c / max(nl, 1)**.5]
    return C2[k]
def one_fine(r): return fine(r)
def c2(r):
    """c1 of this pair plus the expected chance links of the first peak in all other lists it was tried against."""
    t = [q for q in R['tried'].get(str(r['na']), []) if q != P[r['nb']]['key']]; tot = fine(r)[0]; todo = []
    for q in t:
        k = f"all {r['A']} {kk(P[r['na']]['key'])} {kk(q)}"
        if k in C2: tot += C2[k]
        else: todo.append((k, tuple(q)))
    if todo:
        LA, LL, PP = world(); import desk as D; S = D.Src(PP[r['A']], {LL[q].meta['sector']: LL[q].pk0 for _, q in todo})
        for k, q in todo: C2[k] = float(LA.chance1(S, LL[q], np.random.default_rng(3), 12000, 60)[0]); tot += C2[k]
        cf.write_text(json.dumps(C2, default=float))
    return tot
# the same precision for the links of the null lists: with few random places many of them would read zero
from multiprocessing import Pool
Z = un; key = lambda r: (r['na'], tuple(P[r['nb']]['key'])); jobs = list({key(r): r for r in Z}.values()); world()
with Pool(4) as pool: got = dict(zip(map(key, jobs), pool.map(one_fine, jobs, chunksize=1)))
for r in Z: r['c1'], r['c1e'] = got[key(r)]
C2.update({f"{P[r['na']]['dir']} {r['A']} {kk(P[r['na']]['key'])} {kk(P[r['nb']]['key'])}": list(got[key(r)]) for r in jobs}); cf.write_text(json.dumps(C2, default=float))
fw = [dict(q) for q in P if q['dir'] == 'fwd' and not q['known'] and not q['noisy'] and q['kind'] != 'bad']
for q in fw: q['ecl'] = ahead.pool_rates(q)
def one_pooled(r):
    a, b = P[r['na']], P[r['nb']]; m = b['key'][1]; s_, c_, k_ = map(int, re.findall(r'\d+', b['key'][0])); return ahead.pooled((dict(a, zmin=b['z'], h=dict(z=a['z'])), (s_, c_, k_), [q for q in fw if q['key'][1] == m], sum(l[1] == m for l in R['lists']), 5))
Z3 = un + rev + rsh + sh; k3 = lambda r: f"v3 {P[r['na']]['dir']} {r['A']} {r['B']}"; todo3 = list({k3(r): r for r in Z3 if k3(r) not in C2}.values())      # computed once, with the pool of that round
with Pool(4) as pool: C2.update(zip(map(k3, todo3), [list(map(float, q)) for q in pool.map(one_pooled, todo3, chunksize=1)]))
cf.write_text(json.dumps(C2, default=float)); zs = {m: np.sort([q['z'] for q in fw if q['key'][1] == m]) for m in ('fast', 'slow')}
nls = Counter(l[1] for l in R['lists'])
def one_hit(r): m = P[r['nb']]['key'][1]; return max((zs[m] >= r['zb'] - 1e-6).sum(), 1) / 150000 / nls[m]        # c3 of a single hit among the random places: the least that can be stated
for r in Z3: q = zs[P[r['na']]['key'][1]]; r['c3'] = max(C2[k3(r)][0], one_hit(r)) * max((q >= r['za'] - 1e-6).mean(), .5 / len(q))
desk = {'a': lambda r: sum(scale[rg(q['na'], q['nb'])] for q in rev if q['c3'] <= r['c3']), 'a2': lambda r: sum(scale[rg(q['na'], q['nb'])] for q in rsh if q['c3'] <= r['c3']) / N, 'b': lambda r: sum(q['c3'] <= r['c3'] for q in sh) / N}
old2 = lambda r: 'chance level' if r['c1'] >= .05 else 'linked candidate' if desk1['a'](r['c1']) < .5 and desk1['b'](r['c1']) < .5 else 'possible link'
verdict = lambda r: 'chance level' if r['c3'] >= .01 else '**linked candidate**' if desk['a'](r) < .5 and desk['b'](r) < .5 else 'possible link'
def png(p):
    f, m = p['key']; q = sorted([x for x in P if x['key'] == p['key'] and x['dir'] == 'fwd' and x['z'] >= 7.5], key=lambda x: -x['z'])
    if p['z'] < 7.5: return 'no picture (z < 7.5)'
    n = f'{f}_{m}_fwd'; br = 'HEAD' if p['src'] in ('HEAD', '') else 'origin/' + p['src']; l = [x for x in lite.git('ls-tree', '-r', '--name-only', br, 'results').splitlines() if Path(x).name.startswith(n)]; i = [k for k, x in enumerate(q) if x is p][0] + 1; w = [x for x in l if x.endswith(f'{n}{i}.png')]; return f'`{w[0]}` on `{p["src"]}`' if w else 'not found'
S = {tuple(k.split('~')): v for k, v in json.load(open(W / 'tools/p/notes.json')).items()}
F = R['lists']; nf = sum(p['dir'] == 'fwd' for p in P); nk = sum(p['dir'] == 'fwd' and bool(p['known']) for p in P); C = (.0001, .001, .01, 9)
row = lambda f: ' / '.join(f'{f(c):.1f}' for c in C); f1 = lambda r: '?' if r['dV'] is None else f"{r['dV']:+.2f}"
o = [f'# Links between sectors (session P, round of {now} UTC, 24 December 2026)', '', 'Rules: `PROTOCOL-P.md`; version 2 since 13:40 UTC, version 3 (strength of the peaks) since 14:40 UTC. A link is two TESS peaks that one bound orbit can join. It is not a discovery, and "no match" only covers the lists named by the field owners and by session K.', '',
     f"**State:** {len(F)} peak lists from {len({l[0] for l in F})} CCD-sectors; {nf} forward peaks at z >= 6.5 ({nk} of them known or reported objects) and {len(P) - nf} reversed. Lists with more than 10 reversed peaks at 7.5 (`noisy`) count nowhere: {', '.join(f'{l[0]} {l[1]}' for l in F if l[3]) or 'none so far'}. Pairs without a known object: {sum(pairs['fwd'].values())} forward, {sum(pairs['rev'].values())} reversed.", '',
     *(W / 'tools/p/head.md').read_text().splitlines(), '## Links without a known object, c3 below 0.01', '| First peak | Second peak | z | Speed px/day | Orbit from the two lines | T (limit 16.8) | dV | c1 | c2 | c3 | desk (a) / (a2) / (b) | Verdict |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
top = sorted([r for r in un if verdict(r) != 'chance level'], key=lambda r: (r['c3'], -r['za'] - r['zb'])); more = []; near = []
def line(r): a, b = P[r['na']], P[r['nb']]; return f"| {r['A']} | {r['B']} | {r['za']:.1f}, {r['zb']:.1f} | {a['v']:.2f}, {b['v']:.2f} | r {r['r']:.1f} +- {r['sigma_r']:.1f}, a {r['a']:.1f}, e {r['e']:.2f}, i {r['i']:.1f}, q {r['q']:.1f} | {r['T']:.1f} | {f1(r)} | {r['c1']:.3f} +- {r['c1e']:.3f} | {c2(r):.2f} | {'under 0.00001' if r['c3'] < 1e-5 else format(r['c3'], '.5f')} | {desk['a'](r):.1f} / {desk['a2'](r):.1f} / {desk['b'](r):.1f} | {verdict(r)} |"
for r in top + near: more.append(f"- {r['A']} with {r['B']}: pictures {png(P[r['na']])}; {png(P[r['nb']])}." + (' ' + S[r['A'], r['B']] if (r['A'], r['B']) in S else ''))
o += [line(r) for r in top] + [] + ['', '- **c1**: chance links expected for this first peak with the unmatched peaks of this second list, in practice with the partner itself. **c2**: the same summed over all lists it was tried against. ', '- **c3**: chance links expected in an average list on that CCD with peaks at least as strong as these two. Where no random place linked, the value of one hit is given, which is an upper limit. **desk**: how many links with a c3 this small the null lists give over all pairs tried: (a) reversed lists, (a2) reversed lists at random places, (b) forward lists at random places.', *more]
rest = [r for r in un if verdict(r) == 'chance level']; o += ['', f"**How to read this table:** {len(top)} links are listed; at this level the null lists give {desk['b'](dict(c3=.01)):.0f} to {desk['a'](dict(c3=.01)):.0f}. So a large part of the table, above all its lower half and the rows with a high T or no dV, is chance. The rows at the top with small T are the ones to follow. Fields without injections (S43 1-2, S59 1-2, S73) have no brightness check. For fast tracks of 14 px/day and more the reversed lists are not a fair null: crossing main-belt asteroids lift forward peaks (`ALERT-FABLE.md`, session R, 14:21 UTC). There (b), made of the forward lists themselves, is the number to use."]
old = {('s9-1-4-fast-184-50', 's23-1-3-fast-1045-196'), ('s2-1-3-fast-772-1438', 's30-1-3-fast-1481-755'), ('s3-1-3-fast-1315-1828', 's30-1-3-fast-1518-522'), ('s23-1-2-slow-729-253', 's50-1-2-slow-1306-212'), ('s19-1-4-slow-72-1900', 's73-1-3-slow-1918-1537'), ('s3-1-3-slow-374-1776', 's30-1-3-slow-48-1741')}
o += ['', f'Other links without a known object: {len(rest)} with c3 of 0.01 or more, at chance level (`results/part-linker/links.json`).', '', '## Chance level of the whole desk', 'Links that pass T, by c3.', '', '| Pairs | c3 <= 0.0001 / 0.001 / 0.01 / any |', '|---|---|', f"| forward, no known object | {row(lambda c: sum(r['c3'] <= c for r in un))} |", f"| (a) reversed lists, scaled to the forward pairs | {row(lambda c: desk['a'](dict(c3=c)))} |", f"| (a2) the same at random places, mean of {N:.0f} | {row(lambda c: desk['a2'](dict(c3=c)))} |", f"| (b) forward lists at random places, mean of {N:.0f}, without copies of real links | {row(lambda c: desk['b'](dict(c3=c)))} |", '', 'Scale of (a): ' + ', '.join(f'{k} {v:.2f}' for k, v in sorted(scale.items())) + f". Reversed links before scaling: {len(rev)}.", '',
      '## Known objects, the test of the linker', f"{len(same)} of {len(same) + len(lost)} pairs of the same known object pass" + (f"; {len(lost)} fail version 2: " + '; '.join(f"{r['A']} + {r['B']} ({r['ka']}, T {'-' if r['T'] is None else round(r['T'], 1)})" for r in lost) if lost else '') + f". Links of a known object with something else: {len(cross)}" + (': ' + '; '.join(f"{r['A']} ({r['ka'] or 'no match'}) with {r['B']} ({r['kb'] or 'no match'}), T {r['T']:.1f}" for r in cross) if cross else '') + '.', '', 'Where only one side is named, the other is usually the same object, not listed by the owner of that field: worth a look by session K.', '',
      '## Links of version 1 and what version 2 says', '| Pair | Version 1 (13:09 UTC) | Version 2 |', '|---|---|---|'] + [f"| {a} + {b} | {'fails on brightness' if '1315-1828' in a else 'best link, 0.017; known since (2026 XB1)' if '374-1776' in a else 'possible link'} | " + next((f"{'passes' if r['good'] else 'fails'}, T {'over the limit from the orbit or perihelion' if r['T'] is None else round(r['T'], 1)}" for r in allreal if r['A'] == a and r['B'] == b), 'no link') + ' |' for a, b in sorted(old)]
g = defaultdict(set)
for r in un: g[r['na']].add(r['nb']); g[r['nb']].add(r['na'])
tri = {tuple(sorted((i, j, k))) for i in g for j in g[i] for k in g[j] if k in g[i] and len({i, j, k}) == 3}; o += ['', f'Sets of three sectors where every pair links: {len(tri)}' + (': ' + '; '.join(', '.join(P[i]['id'] for i in t) for t in tri) if tri else '') + '.']
op = [i for i, p in enumerate(P) if p['dir'] == 'fwd' and p['z'] >= 7.5 and not p['known'] and p['kind'] != 'bad']; lk = {i for r in top for i in (r['na'], r['nb'])}; o += ['', '## Not checked here', '- Peaks below z 6.5, pairs of two peaks below z 7.0, and backward orbits nearer than about 13 au, which the search does not cover.', '- Orbits with perihelion under 2 au.', '- The widths of distance and brightness come from injections in one field (S19 1-2) and were widened to cover the known objects.', '- No image was looked at by this desk. The pictures are those of the field owners.', f'- Of {len(op)} open peaks at z >= 7.5 (no known object, not called residue by the owner), {len([i for i in op if i in lk])} are in a link listed above. For most of the others no suitable second sector has been searched yet.']
(W / 'LINKS.md').write_text('\n'.join(o) + '\n'); keep = [dict({k: v for k, v in r.items() if k not in ('par', 'la', 'lb')}, state=dict(par=r['par'], t0=r['t0'])) for r in L if r['kind'] in ('real', 'rev')]; json.dump(dict(time=now, version=2, links=keep, null=dict(n=N, forward=[[r['A'], r['B'], r['c1'], r['T'], r['c3']] for r in sh], reversed=[[r['A'], r['B'], r['c1'], r['T'], r['c3']] for r in rsh])), open(OUT / 'links.json', 'w'), default=float)

# ---------------------------------------------------------------- next fields
CL = ahead.claims(); FL = {(int(r['sector']), int(r['cam']), int(r['ccd'])): r['part'] for r in csv.DictReader(open(W / 'FIELDS.csv'))}; bf = W / 'BOXES.csv'; old = list(csv.DictReader(open(bf))) if bf.exists() else []; seen = {(r['peak'], r['field'], r['range']) for r in old}; col = ['written_utc', 'peak', 'peak_z', 'field', 'range', 'share_on_ccd', 'x_lo', 'x_hi', 'y_lo', 'y_hi', 'speed_lo', 'speed_hi', 'vx_lo', 'vx_hi', 'vy_lo', 'vy_hi', 'band_px', 'chance_expected', 'field_state_when_written']; V = {}; nb = 0
for p in A['peaks']:
    for r in p['rows']:
        f = (r['sector'], r['cam'], r['ccd']); s = CL.get(f)
        if p['w'] > 0: V.setdefault(f, []).append((p, r))
        if p['w'] == 0 or (f not in FL and r['frac'] < .3): continue
        k = (p['id'], f"s{f[0]:04}_{f[1]}_{f[2]}", r['mode'])
        if k in seen: continue
        old.append(dict(zip(col, [time.strftime('%Y-%m-%dT%H:%M', time.gmtime()), k[0], round(p['z'], 1), k[1], k[2], r['frac'], *r['x'], *r['y'], *r['v'], *r['vx'], *r['vy'], f"{r['band'][0]}x{r['band'][1]}", '' if r['chance'] is None else r['chance'], 'free' if not s else f'{s[1]} on {s[0]}']))); nb += 1
with open(bf, 'w', newline='') as fh: w = csv.DictWriter(fh, col); w.writeheader(); w.writerows(old)
val = lambda p, r: p['w'] * r['frac'] / (1 + (r['chance'] if r['chance'] is not None else .3) / .05)
ahead.headers(sorted({f[0] for f in V}))
AF = {f: ahead.asteroids(*f) for f in V}; score = {f: sum(val(p, r) for p, r in q) * (.2 if AF[f] else 1) for f, q in V.items()}; free = [f for f in score if f not in CL and f[0] > 0]; best = sorted(free, key=lambda f: -score[f] / ahead.COST(f[0])**.5)[:10]
b = [f'## {now} UTC', '', '| Rank | Field | In `FIELDS.csv` | About min | Value | Peaks it can settle: share of orbits on the CCD, 95% box, speed, expected chance links |', '|---|---|---|---|---|---|']
for n, f in enumerate(best, 1):
    q = sorted(V[f], key=lambda t: -val(*t)); d = '<br>'.join(f"{p['id']} (z {p['z']:.1f}): {r['frac']:.0%}, x {r['x'][0]:.0f} to {r['x'][1]:.0f}, y {r['y'][0]:.0f} to {r['y'][1]:.0f}, band {r['band'][0]} x {r['band'][1]}, {r['v'][0]:.1f} to {r['v'][1]:.1f} px/day ({r['mode']}), chance {r['chance'] if r['chance'] is not None else 'n/a'}" for p, r in q[:4] if val(p, r) > .005); b.append(f"| {n} | **S{f[0]} {f[1]}-{f[2]}** | {'part ' + FL[f] if f in FL else 'no: second-epoch run'}{', asteroids' if AF[f] else ''} | {ahead.COST(f[0])} | {score[f]:.2f} | {d}{'<br>and %d more in BOXES.csv' % (len(q) - 4) if len(q) > 4 else ''} |")
hd = '''# Next fields: which unsearched CCDs would settle the most open peaks (session P)

Newest list first; take the first free field of the newest list. Claim it as usual. Run the pipeline unchanged.
**Value** = sum over open peaks of (weight of the peak) x (share of its orbits on the CCD) / (1 + expected chance links / 0.05). Weight: 0.8 at z 10 and more, 0.6 at 9, 0.4 at 8, 0.15 below; a third of that for fast peaks of 14 px/day and more below z 9 (session R: about 1.2 false ones per field); other weights with reasons in `tools/p/states.csv`. The ranking divides by the square root of the time.
**Boxes** hold 95% of the bound orbits that fit the track's line within its errors and, since 13:40 UTC, the distance that the curve inside the sector gives; earlier boxes are longer. All boxes, with the time they were written and the state of the field then, are in `BOXES.csv`; a line there is never changed. A match needs z >= 6.5, the box widened by 15 px, the speed within 0.5 px/day, one orbit for both, and fewer than 0.05 chance links.
Fields near the ecliptic and far from opposition are counted at one fifth: main-belt asteroids there slow down to under 25 px/day and fill the peak lists. The expected chance uses the length and speeds of the lists so far, so it is too low for such fields. Elsewhere it is rough: against four pairs of lists searched since, it was right within a factor of 2 or 3 twice, and 7 and 17 times too low in the other two (`tools/p/test_ahead.py`). The measured c1 in `LINKS.md` is the one that counts.
A box with an expected chance over 0.05 cannot make a linked candidate alone. It can still show a peak that a third sector then tests.
'''
tb = [r for r in old if ' + ' in r['peak'] and r['field'] not in ('s0100_1_2', 's0092_1_1')]; lab = lambda f: 'S%d %s-%s' % (int(f[1:5]), f[6], f[8]); st = lambda f: CL.get((int(f[1:5]), int(f[6]), int(f[8])))
if tb: b = b[:2] + ['**First: a third sector for linked pairs.** The joint orbit of two sectors gives a box of a few hundred pixels at most, so one field decides.', '', '| Field | Pair | z | 95% box (search it widened by 30 px) | px/day | State |', '|---|---|---|---|---|---|'] + [f"| **{lab(r['field'])}** | {r['peak']} | {r['peak_z'].replace(' ', ', ')} | x {r['x_lo']} to {r['x_hi']}, y {r['y_lo']} to {r['y_hi']} (written {r['written_utc'][11:]}) | {r['speed_lo']} | {' '.join(st(r['field'])) if st(r['field']) else 'FREE'} |" for r in tb] + ['', '**Then: a second sector for open peaks.**', ''] + b[2:]
nf_ = W / 'NEXT-FIELDS.md'; prev = nf_.read_text().split('\n## ', 1)[1] if nf_.exists() and '\n## ' in nf_.read_text() else ''; of = W / 'NEXT-FIELDS-OLD.md'; o0 = of.read_text().split('\n', 2)[2] if of.exists() else ''
of.write_text('# Old lists of the linking desk, for the record only. Do not take fields from here; see NEXT-FIELDS.md\n\n' + ('## ' + prev.strip() + '\n\n' if prev else '') + o0); dn = sorted(f for f, q in CL.items() if q[1] == 'done')
nf_.write_text(hd.replace('Newest list first; take the first free field of the newest list. Claim it as usual.', 'One list, always the current one (old ones: `NEXT-FIELDS-OLD.md`). **Before you claim, read the claims of all branches:** S34 1-4 and S37 1-2 were claimed twice.') + '\n' + '\n'.join(b) + '\n\nDone on some branch, do not run again: ' + ', '.join(f'S{f[0]} {f[1]}-{f[2]}' for f in dn) + '.\n'); print(now, 'links listed:', len(top), 'new boxes', nb, 'best', best[:5])
for r in top: print(r['A'], r['B'], 'T %.1f' % r['T'], 'c1 %.3f c3 %.6f' % (r['c1'], r['c3']), 'dV', r['dV'], verdict(r))
