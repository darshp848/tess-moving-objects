"""File check, line by line. python check4.py FILE.psv headers.json three/positions.json three/second/measured.json open/second/measured.json OUT.json
Place = second program, error = larger of the two, magnitude = first program, time = header start + half the exposure."""
import sys, json, math, hashlib, datetime as D
F, H, A, B2, B1, O = sys.argv[1:]; raw = open(F, 'rb').read(); T = raw.decode('ascii'); H = {h['image']: h for h in json.load(open(H))}; A = json.load(open(A))['A35']; A = A['positions'] if isinstance(A, dict) else A; A = {a['image']: a for a in A}
Q = {m['name']: m for m in json.load(open(B1))['measurements'] if m['object'] == 'Q'}; M = {m['name']: m for m in json.load(open(B2))}; E = []; N = []; rows = []; h = None; stn = None; seen = set()
if not T.startswith('# version=2022\n'): E.append('first line')
long = [i + 1 for i, l in enumerate(T.split('\n')) if l[:1] in '#!' and len(l) > 80]; N.append(f'comment lines longer than 80 characters: {long}')
for i, l in enumerate(T.rstrip('\n').split('\n'), 1):
    if l.startswith('! mpcCode'): stn = l.split()[-1]
    if l[:1] in '#!': continue
    c = l.split('|')
    if c[0] == 'permID': h = c; continue
    if len(c) != len(h): E.append(f'line {i}: {len(c)} fields'); continue
    p = dict(zip(h, c)); k = p['obsSubID']; a = A[k]; g = H[k]; e = []
    if k in Q: q = Q[k]; ra, de, er = q['ra'], q['dec'], q['err_as']
    else:
        m = M.get(k) or M.get(k + '_ori') or next(v for n, v in M.items() if n.startswith(f"decam-{a.get('expnum')}-") and n.endswith('-' + str(a.get('chip')))); s = min(m['sources'], key=lambda s: math.hypot(s['ra'] - a['ra_deg'], s['dec'] - a['dec_deg'])); ra, de, er = s['ra'], s['dec'], s['err_total_arcsec']
    if p['ra'] != f'{ra:.7f}' or p['dec'] != f'{de:+.7f}': e.append(f"place {p['ra']} {p['dec']} against {ra:.7f} {de:+.7f}")
    if p['rmsRA'] != f"{max(a['rms_ra'], er[0]):.3f}" or p['rmsDec'] != f"{max(a['rms_dec'], er[1]):.3f}": e.append('error is not the larger of the two')
    if p['stn'] != stn or p['stn'] != ('X11' if 'VST' in str(g.get('TELESCOP')) else 'W84'): e.append('station')
    if abs(g['file_minus_header_s']) > 1: e.append('time')
    if abs(float(p['exp']) - float(g['EXPTIME'])) > .5: e.append('exposure')
    bd = {'Pg': 'g', 'Pr': 'r', 'Pi': 'i', 'Pz': 'z', '': 'V'}[p['band']]
    if str(g['FILTER']).strip()[0] != bd: e.append(f"band {p['band']} against {g['FILTER']}")
    if p['band'] and (abs(float(p['mag']) - a['mag']) > .006 or not p['rmsMag'] or p['photCat'] != 'PS1_DR2'): e.append('magnitude')
    if g.get('EXPNUM') and 'expnum' in p['remarks'] and str(g['EXPNUM']) not in p['remarks']: e.append('exposure number')
    if p['stn'] == 'W84' and g.get('PROPID') not in p['remarks']: e.append(f"program {g.get('PROPID')}")
    if D.datetime.fromisoformat(p['obsTime'].rstrip('Z')) > D.datetime(2026, 12, 25): e.append('date in the future')
    key = (p['stn'], p['obsTime'][:19]); e += ['twice'] if key in seen or (p['ra'], p['dec']) in seen else []; seen |= {key, (p['ra'], p['dec'])}
    if p['trkSub'] != 'TMOA35' or p['mode'] != 'CCD' or p['astCat'] != 'Gaia3': e.append('fixed fields')
    dE, dN = (ra - a['ra_deg']) * 3600 * math.cos(math.radians(de)), (de - a['dec_deg']) * 3600; se = [math.hypot(a['rms_ra'], er[0]), math.hypot(a['rms_dec'], er[1])]
    if max(abs(dE), abs(dN)) > .15 or abs(dE) > 3 * se[0] or abs(dN) > 3 * se[1]: e.append('the two programs differ too much')
    rows.append(dict(line=i, image=k, middle_from_header=g['middle_utc'], file_minus_header_s=g['file_minus_header_s'], filter=g['FILTER'], program=g.get('PROPID'), pi=g.get('PROPOSER'), second_minus_first=[round(dE, 3), round(dN, 3)], errors=e)); E += [f'line {i} {k}: {x}' for x in e]; print(i, k, e or 'ok', g['file_minus_header_s'], g['FILTER'], g.get('PROPID'), g.get('PROPOSER'))
sha = hashlib.sha256(raw).hexdigest(); print(sha[:16], len(rows), 'errors', E, N); json.dump(dict(sha256=sha, errors=E, notes=N, lines=rows), open(O, 'w'), indent=1)
