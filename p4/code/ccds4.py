"""All DECam chips known to the viewer (also those that DR11 left out) near the path; date first from the exposure number, then from the header. -> S/q/l4_ccds.json"""
import os, json, zlib, requests, numpy as np, lists4 as l; from concurrent.futures import ThreadPoolExecutor; from matplotlib.path import Path; from astropy.io import fits
UA = {'User-Agent': 'astro-research-client/1.0'}
E = ([13189, 229000, 348028, 474000, 488158, 562813, 660462, 670328, 678321, 764669, 775008, 790821, 998925, 1004502, 1261923, 1320859, 1321786, 1326769, 1500000], [56203.2, 56550., 56884.3, 57263., 57324., 57611.2, 57955.2, 57987.2, 58013.1, 58342.2, 58348., 58427., 59352.4, 59367.4, 60302., 60546.3, 60548.27, 60564.1, 61150.])
J = np.arange(2456180.5, 2461400, 8.); A, D = l.places(J)
def box(i):
    for k in range(3):
        try: return requests.get('https://www.legacysurvey.org/viewer/ccds/', params=dict(ralo=A[i] - .06, rahi=A[i] + .06, declo=D[i] - .06, dechi=D[i] + .06, layer='ls-dr11'), headers=UA, timeout=50).json()['polys']
        except Exception as x: e = x
    return []
def head(n):
    for k in range(3):
        try:
            with requests.get('https://www.legacysurvey.org/viewer/image-data/ls-dr11/' + n.rsplit('-', 1)[0].replace(' ', '-'), headers=UA, timeout=60, stream=True) as r:
                b = b''
                for c in r.iter_content(65536):
                    b += c
                    if len(b) > 200000: break
            b = zlib.decompressobj(31).decompress(b) if b[:2] == b'\x1f\x8b' else b
            i = b.index(b'END' + b' ' * 77); h = fits.Header.fromstring(b[:i + 80].decode('latin1')); return float(h['MJD-OBS']), float(h['EXPTIME']), h.get('PROPID'), h.get('OBJECT')
        except Exception as x: e = x
    return repr(e)[:80]
with ThreadPoolExecutor(3) as p: U = {q['name']: q['radecs'] for r in p.map(box, range(len(J))) for q in r if q['name'].startswith('decam')}
print('chips', len(U), 'exposures', len({n.split()[1].split('-')[0] for n in U}), flush=True); C = []
JJ = np.arange(2456100.5, 2461500, 1.); AA, DD = l.places(JJ)
for n, q in U.items():
    m = np.interp(int(n.split()[1].split('-')[0]), *E) + 2400000.5; k = abs(JJ - m) <= 50
    if k.any() and Path(np.array(q)).contains_points(np.c_[AA[k], DD[k]], radius=.01).any(): C.append(n)
print('to ask', len(C), flush=True); X = {}
for n in C: X.setdefault(n.split()[1].split('-')[0], []).append(n)
with ThreadPoolExecutor(3) as p: H = dict(zip(X, p.map(lambda e: head(X[e][0]), X)))
out = []; print('no header', [e for e in H if isinstance(H[e], str)][:5])
for e, h in H.items():
    if isinstance(h, str): continue
    a, d = l.places([h[0] + 2400000.5 + h[1] / 172800], 'W84')
    for n in X[e]:
        if Path(np.array(U[n])).contains_points([[a[0], d[0]]])[0]: out.append(dict(chip=n, mjd=h[0], exp=h[1], ra=float(a[0]), dec=float(d[0]), propid=h[2], object=h[3])); 
for o in sorted(out, key=lambda o: o['mjd']): print(o)
json.dump(dict(hold=out, all=sorted(U)), open(l.S + '/q/l4_ccds.json', 'w'))
