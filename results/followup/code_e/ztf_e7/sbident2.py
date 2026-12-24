"""JPL sb_ident on dates of 2025 and 2026: RUN:STAGE:DATE:HALFWIDTH ... Prints the bodies that move slower than 5 arcsec per hour."""
import sys, requests, time; from e7 import *; from astropy.time import Time
for a in sys.argv[1:]:
    nm, k, ts, hw = a.split(':'); h, S = pickle.load(open(W + f'run/{nm}/stage_{k}.pkl', 'rb')); C = f.Cloud(S, 100, -30, 2950 if nm[0] in 'pq' else 2650, h=8.); ra, de, _, _ = C.middle(Time(ts).mjd); s = 'M' if de < 0 else ''; x = [ra / 15, abs(de)]; g = [f'{int(v):02}-{int(v * 60 % 60):02}-{v * 3600 % 60:05.2f}' for v in x]
    for i in range(3):
        try: r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params={'sb-kind': 'a', 'mpc-code': '500', 'obs-time': ts, 'two-pass': 'true', 'suppress-first-pass': 'true', 'fov-ra-center': g[0], 'fov-dec-center': s + g[1], 'fov-ra-hwidth': hw, 'fov-dec-hwidth': hw}, timeout=200)
        except requests.RequestException as e: print(nm, ts, type(e).__name__, flush=True); time.sleep(10); continue
        if r.ok: break
        print(nm, ts, 'HTTP', r.status_code, r.text[:150], flush=True); time.sleep(10)
    else: print(nm, ts, 'NO ANSWER', flush=True); continue
    j = r.json(); L = j.get('data_second_pass'); print(nm, ts, 'place', round(ra, 4), round(de, 4), 'half width', hw, 'bodies', None if L is None else len(L), '' if L else str(j)[:200], 'slow:', [x_ for x_ in L or [] if np.hypot(float(x_[7]), float(x_[8])) < 5], flush=True)
