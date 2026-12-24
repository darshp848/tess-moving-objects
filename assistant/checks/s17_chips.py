"""Which chip of which DECam image holds the Sector 17 object's predicted places? Archive index only, one query after the other.
Saves every chip row at each place to s17_chips.json. Chip index counts from zero, so the FITS extension is hdu_idx + 1."""
import json, sys, time, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time()
Q = [('2023-10-25', 26.0925, 17.8425, ['c4d_231025_0312', 'c4d_231025_0320', 'c4d_231025_0350']), ('2024-11-09', 28.7978, 16.6080, ['c4d_241109_0225', 'c4d_241109_0235']),
     ('2024-09-08', 30.5263, 17.5114, ['c4d_240908_0819']), ('2017-09-21', 5.0482, 23.5286, ['c4d_170921_0532']), ('2014-08-13', 353.2785, 25.5664, ['c4d_140813_0747'])]
out = {}
for n, ra, de, keys in Q:
    u = 'https://astroarchive.noirlab.edu/api/sia/vohdu?' + urllib.parse.urlencode({'POS': f'{ra:.5f},{de:.5f}', 'SIZE': '0.002', 'VERB': 3, 'instrument': 'decam', 'proc_type': 'instcal', 'prod_type': 'image', 'limit': 3000, 'format': 'json'})
    v = None
    for k in (1, 2):
        try: v = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-urllib'}), timeout=75).read()); break
        except Exception as e: print(n, 'try', k, type(e).__name__, str(e)[:120], round(time.time() - T0), 's')
    if v is None: continue
    rows = [x for x in v if isinstance(x, dict) and x.get('archive_filename')]; out[n] = {'ra': ra, 'dec': de, 'rows': rows}
    if rows and len(out) == 1: print('keys', sorted(rows[0]))
    hit = [x for x in rows if any(k in x['archive_filename'] for k in keys)]
    print(f'{n}: {len(rows)} chip rows at the place, {len(hit)} from the wanted images; {time.time() - T0:.0f} s')
    for x in hit: print('    ', x['archive_filename'].split('/')[-1], 'hdu_idx', x.get('hdu_idx'), 'centre', x.get('ra_center'), x.get('dec_center'), x.get('md5sum') or x.get('fitsfile') or x.get('url'))
    json.dump(out, open('s17_chips.json', 'w'))
print('done', round(time.time() - T0), 's')
