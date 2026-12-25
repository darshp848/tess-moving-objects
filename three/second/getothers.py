"""Fetch up to 3 chips from other nights that cover a place, from the Legacy Surveys viewer exposure list.
Usage: python getothers.py SCRATCH"""
import requests, re, os, sys, time, json
S = sys.argv[1]; H = {'User-Agent': 'research-client/1.0'}
HERE = os.path.dirname(os.path.abspath(__file__))
places = {}
for e in json.load(open(HERE + '/list.json')):
    if e['kind'] == 'viewer' and int(e['name'].split('-')[1]) in (815828, 815832, 964144, 861453, 899728):
        places.setdefault((e['ra'], e['dec']), []).append(int(e['name'].split('-')[1]))
for (ra, dec), mine in places.items():
    r = requests.get('https://www.legacysurvey.org/viewer/exposures/', params=dict(ra=ra, dec=dec, layer='ls-dr11'), headers=H, timeout=60)
    ccds = re.findall(r'ccd/ls-dr11/(decam-(\d+)-([NS]\d+))\.xhtml[^>]*>decam (\w+) \d+ \w+</a>, ([\d.]+) sec.*?CP/V[\d.]+/CP(\d+)/', r.text, re.S)
    nights = {c[5] for c in ccds if int(c[1]) in mine}
    oth = [c for c in ccds if c[5] not in nights and all(abs(int(c[1]) - m) > 200 for m in mine)]
    oth.sort(key=lambda c: -float(c[4]))
    print(ra, dec, 'listed', len(ccds), 'other nights', [(c[0], c[3], c[4], c[5]) for c in oth], flush=True)
    for c in oth[:3]:
        for k, u in (('image', 'image-data'), ('dq', 'dq-data')):
            f = S + '/sec/img/%s.%s.fits' % (c[0], k)
            if os.path.exists(f) or os.path.exists(S + '/img/%s.%s.fits' % (c[0], k)): continue
            q = requests.get('https://www.legacysurvey.org/viewer/%s/ls-dr11/%s' % (u, c[0]), headers=H, timeout=120)
            print(c[0], k, q.status_code, len(q.content), flush=True)
            if q.status_code == 200: open(f, 'wb').write(q.content)
            time.sleep(0.5)
