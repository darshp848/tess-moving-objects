"""Hourly barycentric TESS position from JPL Horizons (ICRF, AU, TDB). Usage: tess_ephem.py DATADIR"""
import sys, requests, numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
D = Path(sys.argv[1])
def get(j):
    for k in range(6):
        try: r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', timeout=60, params=dict(format='json', COMMAND="'-95'",
            OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='VECTORS', CENTER="'500@0'", START_TIME=f"'JD {j}'", STOP_TIME=f"'JD {j+200}'",
            STEP_SIZE="'1h'", VEC_TABLE='1', CSV_FORMAT='YES', REF_PLANE='FRAME', OUT_UNITS="'AU-D'"))
        except Exception: __import__('time').sleep(3+3*k); continue
        t = r.json().get('result', '')
        if '$$SOE' in t: break
    else:
        print(j, t[-300:]); return np.zeros((0, 4))
    return np.array([[float(l.split(',')[i]) for i in (0, 2, 3, 4)] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()])
with ThreadPoolExecutor(2) as p:
    A = np.concatenate(list(p.map(get, np.arange(2458320.5, 2461380, 200))))
A = A[np.unique(A[:, 0], return_index=True)[1]]
np.save(D/'tess.npy', A); print(A.shape, A[0], A[-1], 'largest gap', np.diff(A[:, 0]).max())
