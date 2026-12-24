"""Session F: CADC SSOIS exposure lists (all telescopes) for the median orbit of each TNO-8 branch of a peak. Lists only, no pixels. ssois3.py PEAK"""
import sys, json, pickle, csv, io, time, numpy as np, t8
sys.path.insert(0, '/home/user/wt-s7/tools/b'); import archives as A
from search import known
from astropy.time import Time
pk = sys.argv[1]; S, P, rows = pickle.load(open(t8.W + f'pred_{pk}.pkl', 'rb')); out = {}
d = lambda m: Time(m, format='mjd').to_datetime().strftime('%Y %m %d')
for b, s in S.items():
    k = int(np.argmin(np.abs(s['el']['r7'] - np.median(s['el']['r7'])))); jd = s['jd'][k]; sun, sv = known.sun_state(jd); X = s['bary'][k, :3] - sun[0]; V = s['bary'][k, 3:] - sv[0]; el = A.state_to_elements(X, V, jd - 2400000.5); R = []
    for a_, b_ in ((55200, 57400), (57400, 59200), (59200, 61400)):
        p = dict(lang='en', search='orbel', epoch=f"{el['epoch'] + 2400000.5:.5f}", a=f"{el['a']:.7f}", e=f"{el['e']:.7f}", i=f"{el['i']:.6f}", longi=f"{el['node']:.6f}", peri=f"{el['peri']:.6f}", anom=f"{el['M']:.6f}", epoch1=d(a_), epoch2=d(b_), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
        for t in range(4):
            try:
                tx = A.get(A.SSOIS, p, timeout=120).text
                if tx.startswith('Image'): R += list(csv.DictReader(io.StringIO(tx), delimiter='\t')); break
            except Exception as e: tx = str(e)
            time.sleep(5)
        else: print(b, 'NO ANSWER', a_, b_, tx[:100], flush=True)
    out[b] = dict(elements=el, rows=R); T = {}
    for r in R: T[r['Telescope/Instrument']] = T.get(r['Telescope/Instrument'], 0) + 1
    print(b, {k: round(v, 4) for k, v in el.items()}, T, flush=True); json.dump(out, open(t8.W + f'ssois_{pk}.json', 'w'))
