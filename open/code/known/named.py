"""Joint-orbit test for named short-arc objects (the weak ideas of the lists), many starts, with three tracks moved by 0.5 deg.
named.py KNOWNDIR TRACKS.json  -> named.json"""
import sys; from cloudfit import *; from search import known as kn
TR = {o['no']: o for o in json.load(open(sys.argv[2]))}; out = []
L = 'C76=2025 VE39 C63=2025 VL47 C55=2025 JK12 C55=2026 HX20 C36=2026 AX33 C36=2026 ED122 C36=2026 EN125 C36=2026 ET122 C36=2026 EX134 C36=2026 GE21 C24=2025 KS53 C24=2026 GH26 C15=2000 FY53 C15=2026 GM24 C15=2026 GG27 C15=2026 HH17 C15=2026 HB20 C79=2025 MZ395 C80=2026 HS21 C56=2026 GJ131 C9=2026 HO29 C9=2026 HT18 C69=2026 WM7'
import re
for no, nm in re.findall(r'(C\d+)=(.*?)(?= C\d+=|$)', L):
    ks = np.flatnonzero((Z['name'] == nm) & (Z['src'] == 'MPC')); d = dict(signal=no, object=nm)
    if not len(ks): d['note'] = 'not a one-opposition orbit of MPCORB'; out.append(d); print(d); continue
    k = ks[0]; d['info'] = str(Z['info'][k]); d['tests'] = []
    for x in range(-1, 3):
        o = json.loads(json.dumps(TR[no]))
        if x >= 0: an = 2.1 * x + .7; o['track']['dec'] = (np.array(o['track']['dec']) + .5 * np.sin(an)).tolist(); o['track']['ra'] = (np.array(o['track']['ra']) + .5 * np.cos(an) / np.cos(np.radians(o['track']['dec'][4]))).tolist()
        cl = cloud.Cloud(no, n=600, span=5, track=o); q = np.argsort(cl.p[:, 4]); st = [cl.p[q[j]] for j in (60, 300, 540)]; f = Fit(cl).run(P[k, :n[k]], st); f.pop('best', None); d['tests'].append(f)
    b = d['tests'][0]; d['fits'] = b['p'] >= .01; out.append(d); print(no, nm, d['info'], 'chi2', b['chi2'], 'p', b['p'], 'tess', b.get('tess_chi2'), 'a e i r', b.get('a'), b.get('e'), b.get('i'), b.get('r'), 'moved', [(f['chi2'], f['p']) for f in d['tests'][1:]], flush=True)
json.dump(out, open(D / 'named.json', 'w'), indent=0)
