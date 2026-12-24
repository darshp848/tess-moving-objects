"""Our S13 1-3 objects p1 (869, 1928) and, if a state is given, p3 (1528, 1959), against the TESS-only candidates of Han et al. 2026, Tables 1 and 3."""
import json, subprocess, time, urllib.error
s = open('tno9.py', encoding='utf-8').read().replace('ThreadPoolExecutor(3)', 'ThreadPoolExecutor(1)').replace("2460900.5", "2461300.5").replace('import math, re,', 'import urllib.error, math, re,')
s = s.replace("def vec(body, a, b, step, frame='FRAME'):", "def vec(*k, **w):\n    for n in range(5):\n        try: return vec0(*k, **w)\n        except urllib.error.HTTPError as e:\n            if n == 4: raise\n            time.sleep(2 + 2 * n)\ndef vec0(body, a, b, step, frame='FRAME'):")
exec(compile(s[:s.index('S = [8.857')], 'tno9', 'exec'))
f = json.loads(subprocess.run(['git', '-C', 'tess-moving-objects', 'show', 'origin/fable-followup-2:results/followup/s0013_1_3_869_1928_fit_G.json'], capture_output=True, text=True).stdout)
ep = f['epoch_mjd_tdb'] + 2400000.5; st = np.array(f['state']); A0 = 2458668.5
T = P['10']; sx = at('10', ep); sv = (at('10', ep + .5) - at('10', ep - .5)); C = np.array(f['cov'])
def helio(s):
    global MU
    m, MU = MU, GM['10']; y = s.copy(); y[:3] -= sx; y[3:] -= sv; r = el(y); MU = m; return r
print('p1 read as barycentric, heliocentric elements: a %.2f e %.4f i %.3f q %.2f' % helio(st)); MUb = MU; MU = GM['10']; print('p1 read as heliocentric:                       a %.2f e %.4f i %.3f q %.2f' % el(st)); MU = MUb; print('file says a 52.67 e 0.3615 i 18.530 q 33.63')
bary = abs(helio(st)[0] - 52.67) < abs((lambda m: 0)(0) + [globals().__setitem__('MU', GM['10']), el(st)[0], globals().__setitem__('MU', MUb)][1] - 52.67); print('so the state is', 'barycentric' if bary else 'heliocentric')
s0 = st if bary else st + np.r_[sx, sv]
def show(name, s0, ep, rows):
    y = go(s0, ep, 2460000.5); print(f'{name} at JD 2460000.5, barycentric: a %.2f e %.3f i %.3f q %.2f' % el(y))
    for jd, lab in rows:
        y = go(s0, ep, jd); r = np.linalg.norm(y[:3] - at('10', jd)); e = y[:3] - at('10', jd) * 1.0; print(f'   {lab}: r {r:.2f} au, RA {math.degrees(math.atan2(e[1], e[0])) % 360:.2f} Dec {math.degrees(math.asin(e[2] / r)):.2f} seen from the Sun')
show('p1', s0, ep, ((2460868.5, 'S94 July 2025, Candidate-1 r 34.7'), (2461220.5, 'S105 June 2026, Candidate-1 r 34.5')))
print('MIT Candidate-1: a 64 (+53 -14) e 0.54 +- 0.22 i 18.6 +- 0.12 q 29 +- 4, V 21.9, camera 1 CCD 3 in S94 and S105')
print('seconds', round(time.time() - T0))
