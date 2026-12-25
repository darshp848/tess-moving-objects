"""JPL sb_ident for C76 at two dates (same question as in tight.py, one try each, longer wait). jpl_c76.py WORKDIR"""
import sys, json, math, urllib.request, urllib.parse
J = sorted(json.load(open(sys.argv[1] + '/final_A35.json')), key=lambda j: j['utc_mid'])
for z in (J[0], J[-1]):
    g = lambda v: '%s%02d-%02d-%05.2f' % ('M' if v < 0 else '', int(abs(v)), int(abs(v) * 60 % 60), abs(v) * 3600 % 60); h = z['ra_deg'] / 15; q = {'mpc-code': '807', 'obs-time': z['utc_mid'][:19].replace('T', '_'), 'fov-ra-center': '%02d-%02d-%05.2f' % (int(h), int(h * 60 % 60), h * 3600 % 60), 'fov-dec-center': g(z['dec_deg']), 'fov-ra-hwidth': round(.1 / math.cos(math.radians(z['dec_deg'])), 4), 'fov-dec-hwidth': .1, 'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false'}
    try: a = json.load(urllib.request.urlopen(urllib.request.Request('https://ssd-api.jpl.nasa.gov/sb_ident.api?' + urllib.parse.urlencode(q), headers={'User-Agent': 'python-urllib'}), timeout=280)); print(z['utc_mid'], a.get('n_second_pass'), a.get('error') or a.get('message') or a.get('warning'), a.get('data_second_pass', [])[:4], flush=True)
    except Exception as e: print(z['utc_mid'], repr(e)[:200], flush=True)
