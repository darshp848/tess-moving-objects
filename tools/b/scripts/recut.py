import sys,json,glob; sys.path.insert(0,sys.argv[1]); from search import cuts
import inspect; print(inspect.signature(cuts.good))
for f in sorted(glob.glob('results/part-b/s*_slow.json')):
    d=json.load(open(f))
    for n in ('fwd','rev'):
        for h in d['peaks'][n]:
            try: g=cuts.good(h,'slow')
            except TypeError: g=cuts.good(h)
            if g and not h['good'] and h['z']>=7: print(f,n,h['z'],h['x'],h['y'],h['vx'],h['vy'],h['seg'],h.get('known'))
