"""CFHT exposures and predicted places. cfht_places.py NAME PRIOR OUT"""
import sys; A = sys.argv[1:]; sys.argv = ['x'] + A[:2] + ['-']
import json, legacy, core, numpy as np
H = {h['observationID']: h for h in json.load(open(core.DL.parent / f'work/cadc_{A[0]}.json')) if h['collection'] == 'CFHT'}; o = []
for k, h in sorted(H.items(), key=lambda q: q[1]['mid']): r, d, a, b = legacy.place(h['mid'] + 2400000.5); o.append(dict(exp=k, filt=h['energy_bandpassName'], exptime=float(h['time_exposure']), mid=h['mid'], ra=float(r[0]), dec=float(d[0]), sig=[max(.05, float(a[0])), max(.05, float(b[0]))])); print(k, str(np.datetime64('1858-11-17') + int(h['mid'])), h['energy_bandpassName'], round(float(h['time_exposure'])), 's %.6f' % h['mid'], 'RA %.5f Dec %+.5f' % (r[0], d[0]), '1 sigma %.2f x %.2f"' % (a[0], b[0]))
json.dump(o, open(A[2], 'w'), indent=0)
