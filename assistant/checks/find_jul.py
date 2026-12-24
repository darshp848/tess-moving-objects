"""Where are c4d_180713_004850, _004947, _005044? All DECam files of any kind around that time."""
import json, time, urllib.request
H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}
def q(s, out=('md5sum', 'archive_filename', 'proc_type', 'prod_type', 'dateobs_min', 'caldat', 'exposure', 'ifilter', 'ra_center', 'dec_center', 'release_date', 'proposal', 'filesize')):
    return json.loads(urllib.request.urlopen(urllib.request.Request('https://astroarchive.noirlab.edu/api/adv_search/find/?limit=3000', data=json.dumps({'outfields': list(out), 'search': s}).encode(), headers=H), timeout=45).read())[1:]
for cal in ('2018-07-12', '2018-07-13'):
    r = q([['instrument', 'decam'], ['caldat', cal, cal]]); print(cal, len(r), 'files'); hit = [x for x in r if '_0048' in x['archive_filename'] or '_0049' in x['archive_filename'] or '_0050' in x['archive_filename'] or '_0047' in x['archive_filename']]
    for x in sorted(hit, key=lambda x: x['archive_filename'])[:14]: print('  ', x['archive_filename'].split('/')[-1], x['proc_type'], x['prod_type'], str(x['dateobs_min'])[:19], x['exposure'], str(x['ifilter'])[:6], x['ra_center'], x['dec_center'], x['release_date'], x['filesize'])
r = q([['instrument', 'decam'], ['caldat', '2018-07-12', '2018-07-13'], ['ra_center', 213.6, 216.4], ['dec_center', -29.3, -26.8]]); print('pointing at the place:', len(r))
for x in sorted(r, key=lambda x: x['archive_filename'])[:14]: print('  ', x['archive_filename'].split('/')[-1], x['proc_type'], x['prod_type'], str(x['dateobs_min'])[:19], x['exposure'], x['filesize'])
