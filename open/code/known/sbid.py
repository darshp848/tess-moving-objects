"""JPL sb_ident and IMCCE SkyBoT at one place and time. sbid.py MJD RA DEC MPCCODE"""
import sys, json, math, time, urllib.request, urllib.parse, urllib.error, datetime as dt
m, ra, de = map(float, sys.argv[1:4]); code = sys.argv[4]; x = dt.datetime(1858, 11, 17) + dt.timedelta(days=m); H = {'User-Agent': 'python-urllib'}
g = lambda v: '%s%02d-%02d-%05.2f' % ('M' if v < 0 else '', int(abs(v)), int(abs(v) * 60 % 60), abs(v) * 3600 % 60); h = ra / 15
q = {'mpc-code': code, 'obs-time': x.isoformat()[:19].replace('T', '_'), 'fov-ra-center': '%02d-%02d-%05.2f' % (int(h), int(h * 60 % 60), h * 3600 % 60), 'fov-dec-center': g(de), 'fov-ra-hwidth': round(.1 / math.cos(math.radians(de)), 4), 'fov-dec-hwidth': .1, 'two-pass': 'true', 'suppress-first-pass': 'true', 'req-elem': 'false'}
for k in range(3):
    try: a = json.load(urllib.request.urlopen(urllib.request.Request('https://ssd-api.jpl.nasa.gov/sb_ident.api?' + urllib.parse.urlencode(q), headers=H), timeout=90)); print('JPL', a.get('n_second_pass'), a.get('error') or a.get('message') or a.get('warning'), a.get('fields_second'), sorted(a.get('data_second_pass', []), key=lambda v: float(v[5]))[:6]); break
    except Exception as e: print('JPL', repr(e)[:120]); time.sleep(5)
for k in range(4):
    try:
        r = urllib.request.urlopen(urllib.request.Request('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?' + urllib.parse.urlencode({'-ep': m + 2400000.5, '-ra': ra, '-dec': de, '-rd': .15, '-mime': 'text', '-output': 'object', '-loc': code, '-filter': 0}), headers=H), timeout=60); b = r.read().decode(); 
        if r.status == 200 and 'Flag: -1' in b: print('SkyBoT failed', b[-120:]); time.sleep(6); continue
        print('SkyBoT status', r.status, [l[:120] for l in b.split('\n') if l and l[0] != '#'][:6] or 'nothing within 9 arcmin'); break
    except Exception as e: print('SkyBoT', repr(e)[:120]); time.sleep(6)
