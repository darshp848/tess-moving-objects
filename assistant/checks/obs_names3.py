"""Observer names, one header at a time with long waits, saved after each. For the background."""
import json, sys, time
sys.argv = ['x', 'none']; src = open('obs_names1.py', encoding='utf-8').read().replace('timeout=22', 'timeout=90'); exec(src[:src.index('if len(sys.argv) < 2:')])
try: N = json.load(open('decam_names.json'))
except Exception: N = {}
for go in (1, 2):
    for n, x in json.load(open('decam_ids.json')).items():
        if n in N or not x: continue
        try: N[n] = head(x); print(n, N[n]); json.dump(N, open('decam_names.json', 'w'))
        except Exception as e: print(n, type(e).__name__, str(e)[:80])
        time.sleep(3)
print('have', len(N), 'of 11')
