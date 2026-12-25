"""Summary of the known answers for the wide screen: nights of the object found again, and the verdicts of the joint fits. loose_sum.py loose_pos.json loose_w*.json"""
import sys, json, numpy as np; from collections import Counter
P = json.load(open(sys.argv[1])); out = {}
for f in sys.argv[2:]:
    (k, r), = json.load(open(f)).items(); p = P[k]; W = json.load(open(f.replace('loose_w', 'loose_p'))); z = np.load(p['list'] + '.npz'); key = np.char.strip(np.ascontiguousarray(z['key'][z['s']]).view('S12').ravel()); j = z['jd'][z['s']]; own = (np.char.find(key, p['packed'].encode()) >= 0) & (j > 2433400)
    yr = lambda x: 2000 + (np.asarray(x) - 2451545) / 365.25; got = [x for x in r['lists'][p['list']]['kept'] if p['packed'] in x['key']]; V = {x['name']: x for x in W}; me = [x for n, x in V.items() if p['packed'] in n]
    out[k] = dict(tracklets=int(own.sum()), years=[round(float(v), 1) for v in (yr(j[own]).min(), yr(j[own]).max())], found=len(got), found_years=[round(float(v), 1) for v in (yr([x['jd'] for x in got]).min(), yr([x['jd'] for x in got]).max())] if got else None, joint_fit={a: me[0].get(a) for a in ('verdict', 'why', 'rms_alone', 'rms_joint', 'ours_max_sigma', 'ours_chance', 'converged', 'n')} if me else None, other_names_kept=len(V) - len(me), verdicts_of_others=dict(Counter(x['verdict'] for n, x in V.items() if p['packed'] not in n)), others_not_different=[(n, x.get('n'), x.get('why')) for n, x in V.items() if p['packed'] not in n and x['verdict'] != 'DIFFERENT']); print(k, json.dumps(out[k]))
json.dump(out, open('loose_sum.json', 'w'), indent=0)
