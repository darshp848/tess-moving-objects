"""LINKS.md, NEXT-FIELDS.md, BOXES.csv and results/part-linker/*.json from one round. python tools/p/publish.py RUN.json AHEAD.json"""
import csv, json, re, sys, time
from pathlib import Path
import numpy as np
import lite, ahead, notes
R = json.load(open(sys.argv[1])); notes.label(R['peaks']); A = json.load(open(sys.argv[2])); W = lite.R; P = R['peaks']; L = R['links']; N = R['shifts']; now = time.strftime('%H:%M', time.gmtime()); OUT = W / 'results/part-linker'; OUT.mkdir(parents=True, exist_ok=True)
bright = lambda r: r['dV'] is not None and abs(r['dV']) < .75
rng = lambda r: '-'.join(sorted({P[r['na']]['key'][1], P[r['nb']]['key'][1]}))
L = [dict(r, ka=P[r['na']]['known'], kb=P[r['nb']]['known']) for r in L]; real = [r for r in L if r['kind'] == 'real' and not r['noisy']]; un = [r for r in real if not (r['ka'] or r['kb'])]; norm = lambda q: re.sub(r'^\(\d+\)\s*|\s+V\s.*$|\s*=.*$', '', q or '').strip(); same = [r for r in real if r['ka'] and norm(r['ka']) == norm(r['kb'])]; cross = [r for r in real if (r['ka'] or r['kb']) and norm(r['ka']) != norm(r['kb'])]
rev = [r for r in L if r['kind'] == 'rev' and not r['noisy']]; rsh = [r for r in L if r['kind'] == 'revshift' and not r['noisy']]; sh = [r for r in L if r['kind'] == 'shift' and not (r['ka'] or r['kb'] or r['noisy'])]
cnt = lambda q, c, d=1, m=None: sum(r['c1'] <= c and bright(r) and (m is None or rng(r) == m) for r in q) / d
C2 = {}
cf = lite.C / 'c2.json'; C2 = json.load(open(cf)) if cf.exists() else {}
def world():
    import link_all as LA
    if not hasattr(world, 'L'): world.L, q = LA.load(); LA.setup(world.L, q); world.P = {t['id']: t for t in q if t['dir'] == 'fwd'}
    return LA, world.L, world.P
def fine(r):
    """c1 again with many more random places (60,000 placed, up to 1,000 fitted) and its counting error; once per pair of lists."""
    k = f"fine {r['A']} {P[r['nb']]['key']}"
    if k not in C2:
        LA, LL, PP = world(); import desk; g = LL[tuple(P[r['nb']]['key'])]; S = desk.Src(PP[r['A']], {g.meta['sector']: g.pk0}); c, nl, nfit = LA.chance1(S, g, np.random.default_rng(11), 60000, 1000); C2[k] = [c, c / max(nl, 1)**.5]; json.dump(C2, open(cf, 'w'))
    return C2[k]
def c2(r):
    """c1 of this pair plus the expected chance links of the first peak in all other lists it was tried against."""
    t = [q for q in R['tried'].get(str(r['na']), []) if q != P[r['nb']]['key']]; k = f"rest {r['A']} not {P[r['nb']]['key']} " + ' '.join(sorted(map(str, t)))
    if k not in C2:
        LA, LL, PP = world(); import desk; f = [LL[tuple(q)] for q in t if tuple(q) in LL]
        S = desk.Src(PP[r['A']], {g.meta['sector']: g.pk0 for g in f}) if f else None; C2[k] = float(sum(LA.chance1(S, g, np.random.default_rng(3), 20000, 150)[0] for g in f)); json.dump(C2, open(cf, 'w'))
    return C2[k] + fine(r)[0]
for r in un:
    if r['c1'] < .1: r['c1raw'] = r['c1']; r['c1'], r['c1e'] = fine(r)
def verdict(r):
    a, b = cnt(rev, r['c1']), cnt(sh, r['c1'], N)
    if not bright(r): return 'fails on brightness' if r['dV'] is not None else 'brightness unknown'
    if r['c1'] >= .05: return 'chance level'
    return '**linked candidate**' if a < .5 and b < .5 else 'possible link'
def png(p):
    f, m = p['key']; q = sorted([x for x in P if x['key'] == p['key'] and x['dir'] == 'fwd' and x['z'] >= 7.5], key=lambda x: -x['z'])
    if p['z'] < 7.5: return 'no picture (z < 7.5)'
    n = f'{f}_{m}_fwd'; br = 'HEAD' if p['src'] in ('HEAD', '') else 'origin/' + p['src']; l = [x for x in lite.git('ls-tree', '-r', '--name-only', br, 'results').splitlines() if Path(x).name.startswith(n)]; i = [k for k, x in enumerate(q) if x['n0'] == p['n0']][0] + 1; w = [x for x in l if x.endswith(f'{n}{i}.png')]; return f'`{w[0]}` on `{p["src"]}`' if w else 'not found'
for i, p in enumerate(P): p['n0'] = i
S = {tuple(k.split('~')): v for k, v in json.load(open(W / 'tools/p/notes.json')).items()}
F = sorted({(l[0], l[1]) for l in R['lists']}); nf = sum(p['dir'] == 'fwd' for p in P); nk = sum(p['dir'] == 'fwd' and bool(p['known']) for p in P); T = lambda q, d=1: ' / '.join(f'{cnt(q, c, d):.1f}' if d > 1 else f'{cnt(q, c):.0f}' for c in (.02, .05, .1, 9))
o = [f'# Links between sectors (session P, round of {now} UTC, 24 December 2026)', '', 'Rules: `PROTOCOL-P.md`, written before the first link. A link is two TESS peaks that one bound orbit can join. It is not a discovery, and "no match" only means the lists named by the field owners and session K.', '',
     f'**State:** {len(F)} peak lists from {len({f for f, _ in F})} CCD-sectors; {nf} forward peaks at z >= 6.5 ({nk} of them known objects) and {len(P) - nf} reversed. Lists with more than 10 reversed peaks at 7.5 (`noisy`) count nowhere: {", ".join(f"{l[0]} {l[1]}" for l in R["lists"] if l[3]) or "none so far"}.', '',
     '## Chance level of the whole desk', 'Links with agreeing brightness, by c1 (chance links expected for this peak in this list). Known objects are left out of the forward rows.', '', '| Pairs | c1 <= 0.02 / 0.05 / 0.1 / any |', '|---|---|', f'| forward, no known object | {T(un)} |', f'| (a) reversed lists, velocities turned round | {T(rev)} |', f'| (a2) the same, second list shifted, mean of {N} | {T(rsh, N)} |', f'| (b) forward, second list shifted by 100 to 400 px, mean of {N} | {T(sh, N)} |', '',
     f'Check: {len(same)} links join a known object with itself in another sector; {len(cross)} links join a known object to something else' + (': ' + '; '.join(f"{r['A']} ({r['ka']}) with {r['B']} ({r['kb']}), c1 {r['c1']:.3f}" for r in cross) if cross else '') + '.', '', '## Links without a known object, c1 below 0.05', '| First peak | Second peak | z | Speed px/day | Orbit | chi2/3 | dV | c1 | c2 | desk (a) / (a2) / (b) | Verdict |', '|---|---|---|---|---|---|---|---|---|---|---|']
top = sorted([r for r in un if r['c1'] < .05], key=lambda r: r['c1']); more = []
for r in top:
    a, b = P[r['na']], P[r['nb']]; nt = S.get((r['A'], r['B'])); o.append(f"| {r['A']} | {r['B']} | {r['za']:.1f}, {r['zb']:.1f} | {a['v']:.2f}, {b['v']:.2f} | r {r['r']:.1f} +- {r['sigma_r']:.1f}, a {r['a']:.1f}, e {r['e']:.2f}, i {r['i']:.1f} | {r['chi2']:.1f} | {r['dV'] if r['dV'] is not None else '?'} | {r['c1']:.3f} +- {r['c1e']:.3f} | {c2(r):.2f} | {cnt(rev, r['c1']):.0f} / {cnt(rsh, r['c1'], N):.1f} / {cnt(sh, r['c1'], N):.1f} | {verdict(r)} |"); more.append(f"- {r['A']} with {r['B']}: pictures {png(a)}; {png(b)}." + (' ' + nt if nt else ''))
o += ['', 'c2 is the sum of c1 over all lists the first peak was tried against. "desk" is the number of links at least this good, brightness included, that the null lists give.', ''] + more
rest = [r for r in un if r['c1'] >= .05]; o += ['', f'Other links without a known object: {len(rest)} with c1 of 0.05 or more. They are at chance level and are kept only in `results/part-linker/links.json`.']
# chains: orbits joined by a third sector
from collections import defaultdict
g = defaultdict(set)
for r in un:
    if r['c1'] < .5: g[r['na']].add(r['nb']); g[r['nb']].add(r['na'])
tri = {tuple(sorted((i, j, k))) for i in g for j in g[i] for k in g[j] if k in g[i] and len({i, j, k}) == 3}; o += ['', f'Sets of three sectors where every pair links: {len(tri)}' + (': ' + '; '.join(', '.join(P[i]['id'] for i in t) for t in tri) if tri else '') + '.']
nn = sum(p['dir'] == 'fwd' and p['z'] >= 7.5 and not p['known'] for p in P); lk = {i for r in un if r['c1'] < .05 and bright(r) for i in (r['na'], r['nb'])}; o += ['', '## Not checked here', '- Peaks below z 6.5, and backward orbits nearer than about 13 au, which the search does not cover.', '- The curve of the track inside one sector. The line alone is used, so distances are looser than a joint fit on the images.', '- No image was looked at by this desk. Pictures are those of the field owners.', f'- Of {nn} unmatched peaks at z >= 7.5, {len([i for i in lk if P[i]["z"] >= 7.5])} are in a link with c1 below 0.05. For most of the others the second sector has not been searched yet.']
(W / 'LINKS.md').write_text('\n'.join(o) + '\n'); keep = [dict({k: v for k, v in r.items() if k not in ('par', 'la', 'lb')}, state=dict(par=r['par'], t0=r['t0'])) for r in L if r['kind'] in ('real', 'rev')]; json.dump(dict(time=now, links=keep, shifted=dict(n=N, forward=[[r['A'], r['B'], r['c1'], r['dV']] for r in sh], reversed=[[r['A'], r['B'], r['c1'], r['dV']] for r in rsh])), open(OUT / 'links.json', 'w'), default=float)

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
**Value** = sum over open peaks of (weight of the peak) x (share of its orbits on the CCD) / (1 + expected chance links / 0.05). Weight: 0.8 at z 10 and more, 0.6 at 9, 0.4 at 8, 0.15 below; other weights with reasons in `tools/p/states.csv`. The ranking divides by the square root of the time.
**Boxes** hold 95% of the bound orbits that fit the track's line within its errors. All boxes, with the time they were written and the state of the field then, are in `BOXES.csv`; a line there is never changed. A match needs z >= 6.5, the box widened by 15 px, the speed within 0.5 px/day, one orbit for both, and fewer than 0.05 chance links.
Fields near the ecliptic and far from opposition are counted at one fifth: main-belt asteroids there slow down to under 25 px/day and fill the peak lists. The expected chance uses the length and speeds of the lists so far, so it is too low for such fields. Elsewhere it is rough: against four pairs of lists searched since, it was right within a factor of 2 or 3 twice, and 7 and 17 times too low in the other two (`tools/p/test_ahead.py`). The measured c1 in `LINKS.md` is the one that counts.
A box with an expected chance over 0.05 cannot make a linked candidate alone. It can still show a peak that a third sector then tests.
'''
nf_ = W / 'NEXT-FIELDS.md'; prev = nf_.read_text().split('\n## ', 1)[1] if nf_.exists() and '\n## ' in nf_.read_text() else ''; nf_.write_text(hd + '\n' + '\n'.join(b) + '\n' + ('\n## ' + prev if prev else '')); print(now, 'links c1<.05:', len(top), 'new boxes', nb, 'best', best[:5])
for r in top: print(r['A'], r['B'], 'c1 %.3f' % r['c1'], 'dV', r['dV'], verdict(r))
