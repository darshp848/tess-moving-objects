"""Known-object lists for the chips used here (survey's search/known.py, today's MPCORB)."""
from common import *
for a in ([tuple(map(int, x.split(','))) for x in sys.argv[1:]] or P1):
    try: L = known.load_known(*a); print(a, len(L), flush=True)
    except Exception as e: print('FAIL', a, repr(e)[:300], flush=True)
