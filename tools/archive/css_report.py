"""Apply the rule to the Mt Lemmon / Bok / Spacewatch nights and make the sum. python css_report.py NAME"""
import sys, json, glob, numpy as np; R = '../../results/archive/'; W = '/tmp/claude-0/s/710951617327/scratchpad/css/'; nm = sys.argv[1]
D = {}
for f in glob.glob(R + f'css_{nm}_*of*.json'):
    for d in json.load(open(f)):
        if d['state'] == 'ok' or tuple(d['key']) not in D: D[tuple(d['key'])] = d
D = dict(D)
O = {}
for f in glob.glob(R + f'cssok_{nm}_*.json') + glob.glob(R + 'cssok2_*.json'):
    for d in json.load(open(f)):
        if d['object'] == nm and (tuple(d['key']) not in O or O[tuple(d['key'])]['state'] != 'right'): O[tuple(d['key'])] = d
CL = {(d['night'], d['source']): d for d in json.load(open(R + f'css_header_clock_{nm}.json'))} if __import__('os').path.exists(R + f'css_header_clock_{nm}.json') else None     # A14 and A11: the header clock is condition f
ST = {(p['image'][:-11], p['image'][-10:]): max(v['at_place'] for v in p['stack'].values()) for p in (json.load(open(R + f'{nm}_css_static.json')) if __import__('os').path.exists(R + f'{nm}_css_static.json') else [])}     # nights without subtraction: the deep Pan-STARRS stack at the place
T = []; LIST = {}
for v in json.load(open(R + f'{nm}_catch.json'))['images']: LIST.setdefault((int(v['jd_mid'] - .2), v['source'], '' if v['source'] == 'spacewatch' else v['product'].split('_')[-3]), []).append(v)
for k in sorted(D):
    d = D[k]; o = O.get(k); d['time_label'] = o['state'] if o else 'not checked'; d['asteroids_found'] = f"{o['found']} of {o['tried']}" if o else '-'; w = []
    if CL is not None: c = CL.get((d['night'], k[1]), {}); d['time_label'] = 'right' if 'error' not in c and c.get('date_agrees') and abs(c['used_minus_MJD_s']) < 1 and (c['sidereal_used_minus_header_s'] is None or abs(c['sidereal_used_minus_header_s']) < 60) else 'header clock disagrees'
    d['date_corrected'] = bool(k in LIST and 'jd_header' in LIST[k][0]); d['wrong_time'] = k not in LIST
    if d['state'] != 'ok': d['verdict'] = d['state']; T.append(d); continue
    if d['wrong_time']: w.append('read at the wrong header time, empty control')
    elif d['time_label'] != 'right': w.append('f: time label ' + d['time_label'])
    if (d['key'][1], d['night']) in ST: d['static_sn'] = ST[(d['key'][1], d['night'])]
    if d['star_near'] or abs(d['static_sn']) >= 3.5: w.append('c: ' + ('star near' if d['star_near'] else f"fixed light S/N {d['static_sn']:.1f}"))
    if nm[0] == 'a' and k[1] == 'catalina_bokneosurvey': w.append('c: Bok night, measured by css_bok.py and reported apart')     # A11, A13: no other Bok night, or a detector gap
    d['in_sum'] = not w
    if d['sn'] < 5: w.append('a: below 5')
    if d['controls_ge5'] > 10 * d['controls'] / 1000: w.append(f"b: {d['controls_ge5']} of {d['controls']}")
    if not .7 <= d['best_width'] <= 1.5: w.append(f"d: width {d['best_width']}")
    if d['sn_without_best'] < 3.5: w.append(f"e: {d['sn_without_best']:.1f} without best")
    d['why'] = w; d['verdict'] = 'PASS' if not w else 'below 5' if w == ['a: below 5'] else 'not counted'; T.append(d)
def total(S, tag):
    F, E, X = [], [], []
    for d in S: z = np.load(W + f"ctl_{nm}_{d['key'][0]}_{d['key'][1]}_{d['key'][2]}.npz"); fl = 10 ** (-.4 * (d['G_exp'] - 22)); n = min(701, len(z['f'])); F.append(z['f'][:n] / fl); E.append(z['e'][:n] / fl)
    if not F: return
    n = min(len(f) for f in F); F, E = np.array([f[:n] for f in F]), np.array([e[:n] for e in E]); w = np.where(np.isfinite(F), 1 / E ** 2, 0); F = np.nan_to_num(F); r = (F * w).sum(0) / w.sum(0); s = r * np.sqrt(w.sum(0)); ok = np.isfinite(s) & (w.sum(0) > .5 * w[:, 0].sum()); s = np.r_[s[0], s[1:][ok[1:]]]; n = len(s); chi = float(((F[:, 0] - r[0]) ** 2 * w[:, 0]).sum())
    q = dict(which=tag, nights=len(S), sn=round(float(s[0]), 2), expected_sn=round(float(np.sqrt(w[:, 0].sum())), 2), brightness_ratio=round(float(r[0]), 3), error=round(float(w[:, 0].sum() ** -.5), 3), chi2_between_nights=round(chi, 1), shifted_sets=n - 1, as_high=int((s[1:] >= s[0]).sum()), shifted_scatter=round(float(1.4826 * np.median(abs(s[1:] - np.median(s[1:])))), 2), shifted_mean=round(float(np.median(s[1:])), 2), shifted_max=round(float(s[1:].max()), 2), positive=int((F[:, 0] > 0).sum())); print(q); return q
A = [d for d in T if d.get('in_sum')]; P = [d for d in A if d['verdict'] == 'PASS']; print(nm, 'nights', len(T), 'usable for the sum', len(A), 'pass', len(P)); Q = [total(A, 'all usable nights'), total([d for d in A if d['verdict'] != 'PASS'], 'usable nights that do not pass'), total([d for d in A if d['key'][1] == 'catalina_lemmon'], 'Mt Lemmon only'), total([d for d in T if d['state'] == 'ok' and d['wrong_time'] and not d['star_near'] and abs(d['static_sn']) < 3.5], 'nights read at the wrong header time (should be empty)'), total([d for d in A if d['date_corrected']], 'nights with a corrected date only'), total([d for d in A if d['verdict'] != 'PASS' and d['key'][1] == 'catalina_lemmon'], 'Mt Lemmon nights that do not pass')]
for d in T:
    if d['state'] == 'ok': print(d['night'], d['key'][1][9:16] if 'cat' in d['key'][1] else 'spacew', 'n', d['n'], 'sn %.1f exp %.1f exact %.1f' % (d['sn'], d['sn_expected'], d['sn_exact']), 'dE %.2f dN %.2f +- %.2f' % (d['dE'], d['dN'], d['pos_err']), 'G %.2f exp %.2f' % (d['G'], d['G_exp']), 'ge5', d['controls_ge5'], 'label', d['time_label'], d['asteroids_found'], '|', d['verdict'], '; '.join(d['why']))
    else: print(d['night'], d['state'])
json.dump(dict(object=nm, sums=[q for q in Q if q], nights=T), open(R + f'{nm}_css.json', 'w'), indent=0, default=float)
