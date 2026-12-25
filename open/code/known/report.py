"""Collects the results into open/known.json and the table of open/KNOWN.md. report.py KNOWNDIR TRACKS.json OUTDIR (text: known_head.md, verdicts: verdicts.json, beside this file)"""
import sys, json, os, datetime as dt, collections
D, TRK, OUT = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda f, d: json.load(open(f'{D}/{f}')) if os.path.exists(f'{D}/{f}') else d; LN = lambda f: [json.loads(l) for l in open(f'{D}/{f}')] if os.path.exists(f'{D}/{f}') else []
bound = lambda q: q.get('a', 1) > 0 and q.get('e', 0) < .99
useful = lambda q: q['p'] >= .01 and bound(q) and ('arc_d' not in q or q['arc_d'] >= (4 if q['src'] == 'MPC' else 1))
tr = json.load(open(TRK)); d64 = {r['id']: r for r in J('d64.out', [])}; near = J('near3.json', {}); fits = collections.defaultdict(list); far = {}; itf = {}
for f in ('sig.jsonl', 'sig_orb.jsonl', 'sig_itf.jsonl'):
    for r in LN(f):
        if r.get('error'): continue
        fits[r['no']] += [q for q in r['fits'] if (q['src'] == 'ITF') == (f == 'sig_itf.jsonl')]
        if f == 'sig.jsonl': far[r['no']] = 1
        if f == 'sig_itf.jsonl': itf[r['no']] = r['n_near']
V = json.load(open(HERE + '/verdicts.json')); out = {}; rows = []
for o in tr:
    n = o['no']; N = near.get(n, {}); L = N.get('nearest', []); ob = d64.get(n, {}).get('objects', []); F = [q for q in fits[n] if useful(q)]; v = V.get(n, ['nothing', '']); a = L[0] if L else None; nf = sum(q['src'] != 'ITF' for q in fits[n]); it = 'not run' if n not in itf else '%d, %d fit' % (itf[n], sum(q['src'] == 'ITF' for q in F))
    out[n] = dict(name=o['name'], z=round(o['z'], 1), V_tess=o['V'] and round(o['V'], 1), mid_btjd=o['track']['btjd'][4], mid_radec=[round(o['track']['ra'][4], 5), round(o['track']['dec'][4], 5)], rate_px_day=N.get('rate_px'), pa_deg=N.get('pa'), verdict=v[0], reason=v[1], orbits_within_3deg=N.get('n_within_3deg'), nearest_three=L, like_motion_within_3deg=N.get('like_motion', []), shifted_or_reported=[x for x in ob if x['cls'] != 'CROSS'], bright_asteroids_crossing=[x for x in ob if x['cls'] == 'CROSS'], joint_fits_chance_over_001=F, itf_tracklets_in_cloud=itf.get(n), n_joint_fits=nf, joint_test_done=n in far)
    rows.append('| %s | %s | %.1f | %.1f | %.3f %+.3f | %s | %s | %s | **%s**%s |' % (n, o['name'], o['z'], o['V'] or 0, *out[n]['mid_radec'], '%d; %s' % (N.get('n_within_3deg', 0), "%s %.0f'" % (a['name'], a['sep_arcmin']) if a else 'none'), it, nf if n in far else 'not run', v[0], '. ' + v[1] if v[1] else ''))
def cnt(L, s): return sum(any(useful(q) and q['src'] == s for q in r['fits']) for r in L)
def block(a, b): A = [r for r in LN(a) if not r.get('error')]; B = [r for r in LN(b) if not r.get('error')]; return dict(tracks=len(A), with_MPC_fit=cnt(A, 'MPC'), with_GCT_fit=cnt(A, 'GCT'), with_SKYDEX_fit=cnt(A, 'SKYDEX'), tracks_tracklets=len(B), tracklets_in_cloud=sum(r['n_near'] for r in B), with_tracklet_fit=cnt(B, 'ITF'))
dm = J('dm.out', []); P = lambda L, c, m=99: sum(any(x['cls'] == c and x.get('off_px', 0) < m for x in r['objects']) for r in L); pl = lambda L: dict(tracks=len(L), MATCH=P(L, 'MATCH'), NEAR=P(L, 'NEAR'), WEAK=P(L, 'WEAK'), REPORTED=P(L, 'REPORTED'), REPORTED_within_3px=P(L, 'REPORTED', 3), WEAK_within_3px=P(L, 'WEAK', 3))
C = dict(joint_signals=block('sig.jsonl', 'sig_itf.jsonl'), joint_moved=block('moved.jsonl', 'moved_itf.jsonl'), places_signals=pl(list(d64.values())), places_moved=pl(dm)); print(json.dumps(C, indent=0)); now = dt.datetime.now(dt.timezone.utc)
json.dump(dict(written=now.strftime('%Y-%m-%d %H:%M UTC'), note='No astronomer has checked this. Nothing was sent to anyone.', moved_controls=C, identified=J('ident.json', {}), confirm=J('confirm.json', []), named=J('named.json', []), curves=J('plane.json', []), with_ground_places=J('ground.json', {}), seen_again=J('tight.json', {}), seen_again_short_arcs=J('tight_short.json', {}), signals=out), open(OUT + '/known.json', 'w'), indent=0, default=float)
m, s, x, y = C['joint_moved'], C['joint_signals'], C['places_moved'], C['places_signals']
txt = 'joint fits: %d moved tracks, %d with a fitting MPC object, %d OrbitSift, %d SkyDex (the signals, %d tracks: %d, %d, %d); tracklets: %d moved tracks, %d with a fitting tracklet (signals, %d tracks: %d); places: %d moved tracks, %d within 3 px of a reported orbit moved along itself, %d of a weak one (signals, %d tracks: %d and %d)' % (m['tracks'], m['with_MPC_fit'], m['with_GCT_fit'], m['with_SKYDEX_fit'], s['tracks'], s['with_MPC_fit'], s['with_GCT_fit'], s['with_SKYDEX_fit'], m['tracks_tracklets'], m['with_tracklet_fit'], s['tracks_tracklets'], s['with_tracklet_fit'], x['tracks'], x['REPORTED_within_3px'], x['WEAK_within_3px'], y['tracks'], y['REPORTED_within_3px'], y['WEAK_within_3px'])
open(OUT + '/KNOWN.md', 'w').write(open(HERE + '/known_head.md').read().replace('@TIME@', now.strftime('%d December 2026, %H:%M UTC')).replace('@C@', txt).rstrip() + '\n\n| | Signal | z | V | RA Dec mid-sector | Catalogue orbits within 3 deg; nearest | Tracklets in the cloud | Joint fits tried | Result |\n|---|---|---|---|---|---|---|---|---|\n' + '\n'.join(rows) + '\n')
for r in tr:
    for q in out[r['no']]['joint_fits_chance_over_001']: print(r['no'], q['src'], q['name'], q.get('arc_d'), q['chi2'], q['p'], q['e'], q.get('mag'), q.get('V'))
