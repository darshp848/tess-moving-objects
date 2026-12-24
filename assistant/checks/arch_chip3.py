"""Chip rows of the archive at a place, one query after the other, for calibrated DECam images. Control first (2024, known to hold it)."""
import json, sys, time, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time()
Q = [('control 2024-04-01', 203.93344, 20.77097, 'c4d_240401_041621'), ('2025-06-01', 204.1655, 20.2757, 'c4d_250601_03'), ('2017-03-28', 194.4989, 24.8199, 'c4d_170328_05'), ('2023-05-09', 201.8446, 21.5744, 'c4d_230509_01')]
for n, ra, de, key in Q:
    u = 'https://astroarchive.noirlab.edu/api/sia/vohdu?' + urllib.parse.urlencode({'POS': f'{ra:.5f},{de:.5f}', 'SIZE': '0.002', 'VERB': 3, 'instrument': 'decam', 'proc_type': 'instcal', 'prod_type': 'image', 'limit': 3000, 'format': 'json'})
    for k in (1, 2):
        try: v = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=75).read()); break
        except Exception as e: v = None; print(n, 'try', k, type(e).__name__, e, round(time.time() - T0), 's')
    if v is None: continue
    if n.startswith('control'): print('keys', sorted(v[-1]))
    r = [x for x in v if isinstance(x, dict) and key in json.dumps(x)]
    print(n, len(v) - 1, 'chip rows;', len(r), 'of this night:', round(time.time() - T0), 's')
    for x in r[:6]: print('    ', {q: x[q] for q in x if any(w in q.lower() for w in ('hdu', 'file', 'corner', 'ra', 'dec', 'date', 'url')) and x[q] is not None})
    if not r: print('    dates:', sorted({str(x.get('dateobs_center') or x.get('date_obs') or x.get('dateobs_min'))[:10] for x in v if isinstance(x, dict)})[:25])
