"""Does c4d_180902_060017 (z, 80 s, 2018-09-02 06:00:57) hold the Sector 17 object's place? All its chips from NOIRLab's index, with the 06:20 image as control."""
import json, math, sys, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; A = 'https://astroarchive.noirlab.edu/api/adv_search/find/?limit=400'
def post(u, d):
    for k in (1, 2):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode(), headers=H), timeout=40).read())
        except Exception as e: err = f'{type(e).__name__} {str(e)[:100]}'
    return err
f = post(A, {'outfields': ['md5sum', 'archive_filename', 'dateobs_center', 'exposure', 'ifilter', 'ra_center', 'dec_center', 'proc_type', 'prod_type'], 'search': [['instrument', 'decam'], ['proc_type', 'instcal'], ['prod_type', 'image'], ['caldat', '2018-09-01', '2018-09-02'], ['ra_center', 8.0, 11.4], ['dec_center', 21.6, 24.5]]})
if isinstance(f, str): sys.exit(f)
for x in sorted(f[1:], key=lambda x: x['dateobs_center']):
    n = x['archive_filename'].split('/')[-1]; w = '060017' in n or '061924' in n
    if not w: continue
    ra, de = (9.679564, 23.045938) if '060017' in n else (9.679203, 23.045808)
    h = post(A + '&rectype=hdu', {'outfields': ['md5sum', 'hdu:hdu_idx', 'hdu:ra_center', 'hdu:dec_center'], 'search': [['md5sum', x['md5sum'], 'exact']]})
    if isinstance(h, str): print(n, h); continue
    L = []
    for r in h[1:]:
        if r.get('hdu:ra_center') is None: continue
        dx, dy = (ra - r['hdu:ra_center']) * math.cos(math.radians(de)) * 3600, (de - r['hdu:dec_center']) * 3600; L.append((round(537 - abs(dx)), round(268.6 - abs(dy)), r['hdu:hdu_idx'], round(dx), round(dy)))
    L.sort(key=lambda q: -min(q[0], q[1])); print(n, x['dateobs_center'][:19], x['exposure'], x['ifilter'][:1], len(h) - 1, 'chips; best two (inside by RA side, Dec side in arcsec; hdu_idx; place from chip centre):', L[:2], x['md5sum'], f'{time.time() - T0:.0f} s')
