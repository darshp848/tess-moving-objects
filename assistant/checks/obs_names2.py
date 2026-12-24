"""The three exposures that timed out, one query at a time, then their ids are added to decam_ids.json."""
import importlib.util, json, sys, time
sys.argv = ['x', 'none']; src = open('obs_names1.py', encoding='utf-8').read(); exec(src[:src.index('if len(sys.argv) < 2:')])
I = json.load(open('decam_ids.json')); t0 = time.time()
for o in W:
    if I.get(o['image']) or time.time() - t0 > 40: continue
    try: x = find(o); I[o['image']] = x; print(f'{time.time() - t0:.0f} s', o['image'], x and (x['dateobs_center'], x['proposal'], x['proc_type']))
    except Exception as e: print(f'{time.time() - t0:.0f} s', o['image'], type(e).__name__, str(e)[:100])
json.dump(I, open('decam_ids.json', 'w'))
