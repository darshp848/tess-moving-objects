"""Known-object desk: every forward peak with z >= 7 from all branches, checked with worker D's tool.

  python tools/k/desk.py KNOWN_DATADIR          (from the repository root)

One round: fetch, read all field results, check the peaks not yet checked, write KNOWN.csv and KNOWN-DIFF.md.
Checks are kept in results/known-desk/checks.json, so a round that dies can be started again.

How sure:
  match  an orbit stays within 3 px of the track at five times over the sector, at its own place (no shift along the orbit)
  weak   anything less: NEAR (within 15 px), a poor orbit shifted along itself, a reported orbit that needs a shift or has
         no anomaly, or a published object known only by its CCD and distance
  none   nothing of the above. Bright crossers, tracklets and planets are written in the note, not counted as matches.
"""
import csv, json, re, subprocess, sys, time, traceback
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools' / 'd')]
from known import Known, Track, vec, ang, motion          # noqa: E402
from kernels import _drift_all                            # noqa: E402
from search import geom, load                             # noqa: E402

BRANCHES = ['lead', 'linker', 'methods', 'fable-followup', 'fable-followup-2'] + [f'survey-{c}' for c in 'bcdehjmn']
ZMIN = 7.0
OUT = ROOT / 'results' / 'known-desk'
FIELD = re.compile(r'^results/(part-[\w-]+)/s(\d{4})_(\d)_(\d)(_slow)?\.json$')
TOL_PX = 3.
LISTS = 'L1'        # the lists and their dates are in KNOWN-DIFF.md
now = lambda: datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')


def git(*a):
    return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, text=True, check=True).stdout


def collect():
    """{(field, mode): [peak, ...]} with every distinct forward peak; 'src' lists branch/part that hold it."""
    for _ in range(3):
        try: git('fetch', '-q', 'origin'); break
        except subprocess.CalledProcessError: time.sleep(5)
    blobs, out, seen_branches = {}, {}, {}
    for b in BRANCHES:
        try: tree = git('ls-tree', '-r', f'origin/{b}', 'results')
        except subprocess.CalledProcessError: continue
        seen_branches[b] = git('log', '-1', '--format=%h', f'origin/{b}').strip()
        known = {}
        for line in tree.splitlines():
            meta, path = line.split('\t'); sha = meta.split()[2]
            if path.endswith('_known.json'): known[path] = sha
        for line in tree.splitlines():
            meta, path = line.split('\t'); sha = meta.split()[2]
            m = FIELD.match(path)
            if not m: continue
            part, s, c, k, slow = m.groups(); s, c, k = int(s), int(c), int(k); mode = 'slow' if slow else 'fast'
            if sha not in blobs:
                try: blobs[sha] = json.loads(git('cat-file', 'blob', sha))
                except json.JSONDecodeError: continue
            r = blobs[sha]
            if not isinstance(r, dict) or 'peaks' not in r or 'tref' not in r: continue
            kj = path[:-5] + '_known.json'
            K = None
            if kj in known:
                if known[kj] not in blobs:
                    try: blobs[known[kj]] = json.loads(git('cat-file', 'blob', known[kj]))
                    except json.JSONDecodeError: blobs[known[kj]] = None
                K = blobs[known[kj]]
            L = out.setdefault((f's{s:04}_{c}_{k}', mode), [])
            for h in r['peaks']['fwd']:
                if h['z'] < ZMIN: continue
                p = next((q for q in L if np.hypot(q['x'] - h['x'], q['y'] - h['y']) < 4 and np.hypot(q['vx'] - h['vx'], q['vy'] - h['vy']) < .5), None)
                if p is None:
                    p = dict(h, tref=r['tref'], src=[], worker=[]); L.append(p)
                elif h.get('good') and not p.get('good'):
                    p.update(h, tref=r['tref'])
                if f'{b}:{part}' not in p['src']: p['src'].append(f'{b}:{part}')
                for q in h.get('known') or []:
                    w = ('search.known', q.get('name'))
                    if w not in p['worker']: p['worker'].append(w)
                for q in (K or {}).get('fwd', []) if isinstance(K, dict) else []:
                    if np.hypot(q['x'] - h['x'], q['y'] - h['y']) < 4:
                        for o in q.get('objects', []):
                            if o['cls'] != 'CROSS':
                                w = ('tool-d ' + o['cls'], o['name'])
                                if w not in p['worker']: p['worker'].append(w)
                        if ('tool-d ran', '') not in p['worker']: p['worker'].append(('tool-d ran', ''))
    return out, seen_branches


def field_meta(field):
    f = OUT / 'meta' / f'{field}.json'
    if f.exists(): return json.loads(f.read_text())
    s, c, k = int(field[1:5]), int(field[6]), int(field[8])
    keys = load.frames(s, c, k); n = len(keys)
    mid = next(x for x in (load.grab(keys[j]) for j in range(n // 3, n)) if x[1] is not None)
    stamp = lambda key: (datetime.strptime(re.search(r'tess(\d{13})-', key)[1], '%Y%j%H%M%S').replace(tzinfo=timezone.utc)
                         - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400 + 2451545.0 - 2457000 + 69.184 / 86400
    m = dict(wcs=mid[2].tostring(sep='\n'), t0=stamp(keys[0]), t1=stamp(keys[-1]))
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(m))
    return m


_tiles = {}


def track(field, h):
    m = field_meta(field); w = load.get_wcs(m); t = np.linspace(m['t0'], m['t1'], 9)
    obs = geom.observer(np.array([m['t0'], m['t1']]))
    cx, cy = [int(np.clip(h[k], 0, 2047)) // 256 * 256 + 128 for k in 'xy']
    if 'tx' in h: cx, cy = h['tx'] + 128, h['ty'] + 128
    T = geom.Tile(w, cx, cy, t, obs, h['tref'])
    q = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]
    s = w.all_pix2world(q, 0)
    return dict(btjd=t.tolist(), ra=s[:, 0].tolist(), dec=s[:, 1].tolist())


def reported_in_place(K, tr, name):
    """Largest distance (px) over five times of a reported orbit with a published anomaly, without any shift."""
    B, lim, H, rec = K.supp; best = None
    tt = np.array([tr.t0, (tr.t0 + tr.tm) / 2, tr.tm, (tr.tm + tr.t1) / 2, tr.t1]); P = tr.f(tt)
    k, _ = K.grid(tr.tm + 2457000.)
    for n, r in enumerate(rec):
        if r['name'] != name or r['M'] is None or not r['epoch']: continue
        St = np.array([B[n][0]], float); _drift_all(St, np.array([K.z['tj'][k] - r['epoch']]))
        U = np.array([K.look(t, st=St)[0, :3] for t in tt])
        d = float((ang(U, P) * 3600 / 21).max())
        best = d if best is None else min(best, d)
    return best


def check(K, field, mode, h):
    p = track(field, h); res = K.check(dict(p, id=f"{field} {mode} x{h['x']:.0f} y{h['y']:.0f}"))
    rate, pa = res['rate_px'], res['pa']
    cands = []
    for o in res['objects']:
        c = o['cls']
        if c == 'CROSS': continue
        dv = None
        if o.get('rate') is not None:
            a, b = np.radians(o['pa']), np.radians(pa)
            dv = float(np.hypot(o['rate'] * np.sin(a) - rate * np.sin(b), o['rate'] * np.cos(a) - rate * np.cos(b)))
        d = o['sep_px'][2] if 'sep_px' in o else o.get('off_px')
        sure, how = 'weak', c
        if c == 'MATCH': sure, how = 'match', f"own place, max {max(o['sep_px']):.1f} px over sector"; d = max(o['sep_px'])
        elif c == 'NEAR': how = f"NEAR: max {max(o['sep_px']):.1f} px over sector"
        elif c == 'WEAK': how = f"poor orbit (U={o['U']}, arc {o['arc']}) shifted {o['shift_deg']} of {o['allowed_deg']} deg"
        elif c == 'REPORTED':
            m = reported_in_place(K, Track(dict(p)), o['name']) if o['anomaly_known'] else None
            if m is not None and m < TOL_PX: sure, how, d = 'match', f'reported orbit at its own place, max {m:.1f} px (two-body)', m
            elif m is not None: how = f"reported orbit; own place is up to {m:.0f} px off, fits after shift {o['shift_deg']} deg"
            else: how = f"reported orbit without anomaly: path only, shift {o['shift_deg']} deg"
        cands.append(dict(sure=sure, name=o['name'], d=d, dv=dv, how=how, cls=c, V=o['V'], r=o['r']))
    order = {'MATCH': 0, 'REPORTED': 1, 'NEAR': 2, 'WEAK': 3}
    cands.sort(key=lambda c: (c['sure'] != 'match', order[c['cls']] if c['cls'] != 'REPORTED' or c['sure'] == 'match' else 2.5, c['d'] if c['d'] is not None else 1e9))
    notes = []
    for o in res['objects']:
        if o['cls'] == 'CROSS': notes.append(f"crossed by {o['name']} V {o['V']} ({o['min_px']} px, {o['days_within_3px']} d)")
    for i in (res['itf'] or [])[:4]: notes.append(f"ITF {i['tracklet'].strip()} {i['sep_arcsec']} arcsec mag {i['mag']}")
    for pl in res['planets']:
        mo = pl['moons']
        notes.append(f"{pl['planet']} {pl['sep_deg']} deg" + (f", moons close: {mo['close']}" if isinstance(mo, dict) and mo['close'] else ''))
    return dict(cands=cands, notes=notes, rate=rate, pa=pa, ra=p['ra'][4], dec=p['dec'][4], btjd=p['btjd'][4], n=len(cands))


def tilt(field, h):
    """Orbit tilt (deg) implied by the track, taking no radial speed. Good to a few degrees for distant objects."""
    m = field_meta(field); w = load.get_wcs(m); t = np.linspace(m['t0'], m['t1'], 9); obs = geom.observer(np.array([m['t0'], m['t1']]))
    cx, cy = (h['tx'] + 128, h['ty'] + 128) if 'tx' in h else [int(np.clip(h[k], 0, 2047)) // 256 * 256 + 128 for k in 'xy']
    T = geom.Tile(w, cx, cy, t, obs, h['tref'])
    L = np.cross(T.R0 + h['delta'] * T.n, h['va'] * T.e + h['vb'] * T.q); eps = np.radians(23.4393)
    return float(np.degrees(np.arccos((L @ np.array([0, -np.sin(eps), np.cos(eps)])) / np.linalg.norm(L))))


def published(field, h):
    s, c, k = int(field[1:5]), int(field[6]), int(field[8]); out = []
    for r in csv.DictReader(open(ROOT / 'tools' / 'k' / 'han2026.csv')):
        if (int(r['sector']), int(r['cam']), int(r['ccd'])) != (s, c, k): continue
        out.append((r['name'], float(r['delta_au']), float(r['r_au']), float(r['incl_deg'])))
    return out


def key(field, mode, h):
    return f"{field} {mode} {h['x']:.0f} {h['y']:.0f} {h['vx']:.1f} {h['vy']:.1f}"


def main(D):
    OUT.mkdir(parents=True, exist_ok=True)
    peaks, heads = collect()
    cf = OUT / 'checks.json'; done = json.loads(cf.read_text()) if cf.exists() else {}
    xf = OUT / 'checks_cut.json'
    if xf.exists():
        try: done = dict(json.loads(xf.read_text()), **done)
        except json.JSONDecodeError: pass                      # being written
    K = Known(D); new = 0; t0 = time.time(); last = t0; errors = []
    todo = [(f, m, h) for (f, m), L in peaks.items() for h in L]
    todo.sort(key=lambda a: (not a[2].get('good'), a[0] not in ('s0011_1_4', 's0002_1_3'), -a[2]['z']))
    if len(sys.argv) <= 2: todo = [a for a in todo if a[2].get('good') or key(a[0], a[1], a[2]) in done]      # 'all' adds the cut peaks
    for f, m, h in todo:
        kk = key(f, m, h)
        if kk not in done:
            try: done[kk] = dict(check(K, f, m, h), checked=now()); new += 1
            except Exception as e:
                errors.append(f'{kk}: {e!r}'); traceback.print_exc(); continue
        if time.time() - last > 30:
            last = time.time(); cf.write_text(json.dumps(done)); print(f'{last-t0:.0f}s new {new} of {len(todo)}', flush=True)
    cf.write_text(json.dumps(done))
    rows, diffs = [], []
    of = OUT / 'outside.json'; outside = json.loads(of.read_text()) if of.exists() else dict(ident={}, horizons={})
    matched = {}
    SA = {}
    for q in sorted(OUT.glob('shortarc_peaks*.json')):
        try: SA.update(json.loads(q.read_text()))
        except json.JSONDecodeError: pass
    mv = OUT / 'shortarc_moved.json'; MV = list(json.loads(mv.read_text()).values()) if mv.exists() else []
    long_ = lambda v: next((x for x in v['best'] if x['arc_days'] >= 5), None)
    n_mv = sum(bool(long_(v)) and long_(v)['chi2'] < 2 for v in MV)
    rp = OUT / 'reverse.json'; R_ = json.loads(rp.read_text()) if rp.exists() else {}; rev = R_.get('nearest', {}); han = R_.get('han', {})
    cp = OUT / 'control.json'; C = list(json.loads(cp.read_text()).values()) if cp.exists() else []
    nc = len(C); n_weak = sum(v['sure'] == 'weak' and v['cls'] != 'NEAR' for v in C); n_near = sum(v['sure'] == 'match' or v['cls'] == 'NEAR' for v in C)
    for f, m, h in todo:
        c = done.get(key(f, m, h))
        if c and c['cands'] and c['cands'][0]['sure'] == 'match': matched.setdefault(f, []).append((h['x'], h['y'], c['cands'][0]['name'], m))
    for f, m, h in todo:
        kk = key(f, m, h)
        if kk not in done:
            if not h.get('good'):
                rows.append(dict(field=f, range=m, x=round(h['x'], 1), y=round(h['y'], 1), z=round(h['z'], 2), passed_cuts=0, best_match='', distance_px='', speed_diff_px_day='',
                                 how_sure='not checked', basis='', chance='', speed_px_day=round(float(np.hypot(h['vx'], h['vy'])), 2), pa_deg='', delta_fit_au=round(h['delta'], 1),
                                 ra='', dec='', btjd='', note='', found_on=' '.join(h['src']), lists='', checked=''))
            continue
        c = done[kk]; best = c['cands'][0] if c['cands'] else None
        sure = best['sure'] if best else 'none'; name = best['name'] if best else ''
        notes = list(c['notes']); how = best['how'] if best else ''
        pub = published(f, h)
        near_pub = []
        if pub and m == 'slow' and sure != 'match':
            it = tilt(f, h); notes.append(f'tilt from this track about {it:.0f} deg')
            near_pub = [f'{n} (tilt {i:.0f}, dist {dl})' for n, dl, r, i in pub if abs(h['delta'] / dl - 1) < .25 and abs(it - i) < 5]
        if pub and sure != 'match':
            notes.append('published (Han 2026) on this CCD: ' + ', '.join(f'{n} (dist {dl} au, tilt {i:.0f})' for n, dl, r, i in pub))
            if any(ff == f and np.hypot(h['x'] - x_, h['y'] - y_) < 5 for _, ff, x_, y_ in REVERSE) or (f == 's0007_1_4' and np.hypot(h['x'] - 783.8, h['y'] - 1741.8) < 5):
                near_pub = []; notes.append('has its own ground orbit that differs from the published objects')
            if near_pub and (sure == 'none' or not how.startswith('NEAR')):
                if name: notes.append(f'also a chance-level entry: {name} ({how})')
                sure, name, how, best = 'weak', ' or '.join(near_pub), 'same CCD and sector, distance and tilt agree; no position published; where several peaks of a field agree, at most one can be it', None
        if len(c['cands']) > 1: notes.append('also: ' + ', '.join(f"{o['name']} ({o['sure']}, {o['d']:.1f} px)" if o['d'] is not None else o['name'] for o in c['cands'][1:4]))
        hz = outside['horizons'].get(kk)
        if hz:
            notes.append(f"JPL Horizons for {hz['name']}: {min(hz['sep_px']):.1f} to {max(hz['sep_px']):.1f} px")
            if max(hz['sep_px']) < TOL_PX and sure != 'match' and name == hz['name']: sure, how = 'match', 'JPL Horizons place within 3 px (local orbit was further off)'
        ci = outside['ident'].get(kk)
        if ci: notes.append(ident_note(ci))
        if sure != 'match':
            near = [(np.hypot(h['x'] - a, h['y'] - b), n, mm) for a, b, n, mm in matched.get(f, []) if np.hypot(h['x'] - a, h['y'] - b) < 15]
            if near: notes.append(f'{min(near)[0]:.0f} px from a {min(near)[2]}-range peak matched to {min(near)[1]}')
        for q in csv.DictReader(open(ROOT / 'tools' / 'k' / 'positions.csv')):
            tq = float(q['jd']) - 2457000.
            if not c['btjd'] - 14 < tq < c['btjd'] + 14: continue
            m_ = field_meta(f)
            if not m_['t0'] - 1 < tq < m_['t1'] + 1: continue
            tr = c.get('track') or track(f, h); c['track'] = tr
            off = float(ang(Track(dict(tr)).f([tq])[0], vec(float(q['ra']), float(q['dec']))) * 3600 / 21)
            if off < TOL_PX: sure, name, how = 'match', q['name'], f"published position at BTJD {tq:.2f} is {off:.1f} px from the track ({q['source']})"
            elif off < 30: notes.append(f"{q['name']} published position {off:.0f} px off")
        kind = lambda v: v['cls'] == 'REPORTED' and 'path only' in v['how']
        if sure == 'none' or not C: chance = ''
        elif how.startswith('published position'): chance = 'not calibrated (published position within 3 px)'
        elif how.startswith('same CCD'): chance = '16-21% of 559 slow peaks on other CCDs agree this well in distance and tilt'
        elif sure == 'match' or how.startswith('NEAR'): chance = f'{n_near} of {nc} moved tracks'
        else:
            d_ = best['d']; path = 'path only' in how
            k_ = sum(v['sure'] == 'weak' and v['cls'] != 'NEAR' and kind(v) == path and v['d'] is not None and v['d'] <= max(d_, 1) for v in C)
            chance = f'{k_} of {nc} moved tracks had a weak entry of this kind within {max(d_, 1):.1f} px'
        for q in csv.DictReader(open(ROOT / 'tools' / 'k' / 'identified.csv')):
            if q['field'] != f or np.hypot(h['x'] - float(q['x']), h['y'] - float(q['y'])) > 5: continue
            if sure == 'match' and q['sure'] != 'match': continue
            own = sure == 'match' and name == q['name']
            if not own:
                notes.append(f'desk own test: {sure}' + (f' {name} ({how})' if name else ''))
                sure, name, how, chance = q['sure'], q['name'], ('desk joint fit: ' if 'desk, tools/k/twotracks' in q['basis'] else 'identified by another session: ') + q['basis'], 'not calibrated'
                best = None
        for lab, ff, x_, y_ in REVERSE:
            if ff == f and np.hypot(h['x'] - x_, h['y'] - y_) < 5 and lab in rev:
                v = rev[lab]
                notes.append('reverse test (our ground orbit run to the last-observation day of 4,949 short-arc catalog objects): ' +
                             (f"nearest {v[0]['object']} at {v[0]['sep_arcmin']} arcmin, r {v[0]['r_cat']} against ours {v[0]['r_ours']}" if v else 'none within 1 deg'))
                if lab in han:
                    e_ = han[lab]; nh = e_['nearest_han']
                    notes.append(f"Han 2026 elements (same frame and date): {'agrees with ' + ', '.join(e_['agrees']) if e_['agrees'] else 'no entry agrees'}; nearest {nh['name']}, tilt differs {nh['di_deg']} deg, a by {100 * nh['da_frac']:.0f}%")
        sa = SA.get(kk)
        if sa and sure != 'match':
            x = long_(sa)
            if x and x['chi2'] < 10:
                notes.append(f"short-arc joint fit: {x['name']} (arc {x['arc_days']} d) joins the track with chi2 {x['chi2']} for 8")
                if x['chi2'] < 2 and not how.startswith(('NEAR', 'same CCD', 'identified')):
                    if name and name != x['name']: notes.append(f'also a chance-level entry: {name} ({how})')
                    sure, name, how, best = 'weak', x['name'], f"one orbit joins the track and the places of this {x['arc_days']}-day-arc object (chi2 {x['chi2']})", None
                    chance = f'{n_mv} of {len(MV)} moved tracks had a fit this good with an arc of 5 days or more'
            else: notes.append('short-arc joint fit: no one-opposition object with arc of 5 days or more fits (chi2 < 10)')
        rows.append(dict(field=f, range=m, x=round(h['x'], 1), y=round(h['y'], 1), z=round(h['z'], 2), passed_cuts=int(bool(h.get('good'))),
                         best_match=name, distance_px='' if not best or best['d'] is None else round(best['d'], 1),
                         speed_diff_px_day='' if not best or best['dv'] is None else round(best['dv'], 2), how_sure=sure, basis=how, chance=chance,
                         speed_px_day=round(c['rate'], 2), pa_deg=round(c['pa'], 1), delta_fit_au=round(h['delta'], 1), ra=round(c['ra'], 4), dec=round(c['dec'], 4), btjd=round(c['btjd'], 2),
                         note='; '.join(notes), found_on=' '.join(h['src']), lists=LISTS, checked=c['checked']))
        diffs.append((rows[-1], h))
    rows.sort(key=lambda r: (not r['passed_cuts'], r['how_sure'] != 'none', -r['z']))
    for name_, good_ in (('KNOWN.csv', 1), ('KNOWN-CUT.csv', 0)):
        with open(ROOT / name_, 'w') as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader()
            for r in rows:
                if r['passed_cuts'] == good_: w.writerow(r if good_ else dict(r, note=r['note'][:120], basis=r['basis'][:80]))
    write_diff(diffs, heads)
    n = {s: sum(r['how_sure'] == s and r['passed_cuts'] == 1 for r in rows) for s in ('match', 'weak', 'none')}
    print('ROUND', now(), 'fields', len(peaks), 'peaks', len(rows), 'new', new, 'passed-cuts', n, 'errors', len(errors), 'heads', heads)
    for e in errors[:10]: print('ERR', e)


def ident_note(ci):
    d = ci.get('data') or []
    if not d: return 'JPL sb_ident: nothing within 0.06 deg box'
    F = ci['fields']; i = F.index('Dist. from center Norm (")'); n, dist = min(((r[0], float(r[i])) for r in d), key=lambda v: v[1])
    return f'JPL sb_ident: nearest {n} at {dist:.0f} arcsec' + (' (within 3 px; motion not compared)' if dist < 63 else ' (more than 3 px)')


REVERSE = [('S23 1-2 (729,253) peak 3', 's0023_1_2', 729.4, 253.2), ('S17 1-3 (956,1607)', 's0017_1_3', 955.9, 1606.6), ('S19 1-4 (72,1900) peak 4', 's0019_1_4', 71.9, 1900.3),
           ('S7 1-3 (1666,1977)', 's0007_1_3', 1666.0, 1976.8), ('S6 1-4 (960,1072)', 's0006_1_4', 959.9, 1071.9), ('S19 1-2 (848,803) peak 2', 's0019_1_2', 848.3, 803.2),
           ('S2 1-3 (1545,1356)', 's0002_1_3', 1545.5, 1356.0), ('S11 1-4 (973,1832)', 's0011_1_4', 973.4, 1831.6), ('S17 1-4 (1315,548)', 's0017_1_4', 1315.5, 548.4)]


def norm(s):
    return re.sub(r'[^a-z0-9/]', '', re.sub(r'^\(\d+\)\s*', '', str(s)).lower())


def write_diff(diffs, heads):
    """One line where the desk and the worker's own machine-readable check differ. New lines go on top."""
    f = ROOT / 'KNOWN-DIFF.md'; sf = OUT / 'diff_state.json'
    state = json.loads(sf.read_text()) if sf.exists() else {}
    for r, h in diffs:
        if not r['passed_cuts']: continue
        worker = h['worker']
        names = {norm(n) for how, n in worker if n and how in ('search.known', 'tool-d MATCH', 'tool-d REPORTED', 'tool-d NEAR', 'tool-d WEAK')}
        ran_d = any(how == 'tool-d ran' for how, _ in worker)
        mine = norm(r['best_match'])
        k = f"{r['field']} {r['range']} ({r['x']}, {r['y']}) z {r['z']}"
        line = None
        said = ', '.join(f'{n} [{how}]' for how, n in worker if n) or ('nothing (tool D run)' if ran_d else 'nothing (search.known field list only)')
        if r['how_sure'] == 'match' and not any(mine in n or n in mine for n in names if n):
            line = f"desk MATCH {r['best_match']} ({r['distance_px']} px); worker's files: {said}."
        elif r['basis'].startswith('identified by another'):
            line = None
        elif r['how_sure'] != 'match' and any(how in ('search.known', 'tool-d MATCH') for how, n in worker) and ('tool-d NEAR', r['best_match']) not in worker:
            line = f"desk says {r['how_sure']}" + (f" {r['best_match']} ({r['distance_px']} px, {r['basis']})" if r['best_match'] else '') + f"; worker's files name {said}."
        elif r['how_sure'] == 'weak' and not names and r['basis'].startswith(('NEAR', 'same CCD')):
            line = f"desk has a weak candidate {r['best_match']} ({r['basis']}); worker's files: {said}."
        if line and k not in state: state[k] = dict(line=line, t=r['checked'], n=len(state))
    sf.write_text(json.dumps(state))
    with open(f, 'w') as fh:
        fh.write('# Where the known-object desk differs from a worker\n\nNewest first. Compared with the machine-readable files only (the `known` field and `_known.json`). '
                 'A weak candidate is not a match. No verdict on what is real. Differences from prose in STATUS files are at the end, by hand.\n\n')
        for k, v in sorted(state.items(), key=lambda a: (a[1]['t'], a[1]['n']), reverse=True):
            fh.write(f"- {v['t']} | {k}: {v['line']}\n")
        for extra in ('lists.md',):
            if (OUT / extra).exists(): fh.write('\n' + (OUT / extra).read_text())
        h = OUT / 'diff_hand.md'
        if h.exists(): fh.write('\n' + h.read_text())


if __name__ == '__main__':
    main(sys.argv[1])
