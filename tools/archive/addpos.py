"""Adds a measurement file (meas output) to s17_positions.json. python addpos.py M.json IMAGE JD SITE [FILE]"""
import json, sys
R = '../../results/archive/'; m = json.load(open(sys.argv[1])); P = json.load(open(R + sys.argv[5] if len(sys.argv) > 5 else R + 's17_positions.json')); P = [p for p in P if p['image'] != sys.argv[2]]
P.append({**dict(image=sys.argv[2], key=m.get('file', sys.argv[2]), jd_mid=float(sys.argv[3]) if sys.argv[3] != '-' else m['jd'], site=sys.argv[4]), **m}); json.dump(P, open(R + (sys.argv[5] if len(sys.argv) > 5 else 's17_positions.json'), 'w'), indent=0)
