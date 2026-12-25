"""SDSS frames and Pan-STARRS warps (lists only) that hold P4 on their date. -> S/q/l4_ps.json"""
import io, os, csv, json, sys, requests, numpy as np, lists4 as l; from concurrent.futures import ThreadPoolExecutor
UA = {'User-Agent': 'astro-research-client/1.0'}
def ps(k):
    J = np.arange(2455000.5, 2457100, 3.)[k * 25:(k + 1) * 25]
    if not len(J): return []
    A, D = l.places(J); G = {(round(a, 4), round(d, 4)): j for a, d, j in zip(np.round(A, 5), np.round(D, 5), J)}
    for t in range(3):
        try: r = requests.post('https://ps1images.stsci.edu/cgi-bin/ps1filenames.py', data=dict(filters='grizy', type='warp', sep='comma'), files=dict(file=io.StringIO('\n'.join('%.5f %.5f' % (a, d) for a, d in zip(A, D)))), headers=UA, timeout=60); R = list(csv.DictReader(io.StringIO(r.text))); break
        except Exception as x: R = []; print('again', repr(x)[:60])
    return [dict(mjd=float(q['mjd']), band=q['filter'], file=q['filename'], bad=q['badflag']) for q in R for t in [G.get((round(float(q['ra']), 4), round(float(q['dec']), 4)))] if t and abs(float(q['mjd']) + 2400000.5 - t) <= 1.6]
with ThreadPoolExecutor(3) as p: O = [x for r in p.map(ps, range(28)) for x in r]
json.dump(O, open(l.S + '/q/l4_ps.json', 'w')); from collections import Counter; s = {(round(q['mjd'], 4), q['band']) for q in O}; print(len(O), len(s), Counter((int(2000 + (m - 51544.5) / 365.25), b) for m, b in s))
