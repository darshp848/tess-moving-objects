"""Known asteroids in a frame (JPL sb_ident), for the time check. usage: ident.py out mpc-code obs-time ra dec half-width-deg vmag"""
import sys, urllib.request, json
out, c, t, ra, de, h, vm = sys.argv[1:8]; ra, de = float(ra), float(de); s = 'M' if de < 0 else ''; d = abs(de)
hms = '%02d-%02d-%02d' % (ra//15, ra/15*60 % 60, ra/15*3600 % 60); dms = s+'%02d-%02d-%02d' % (d, d*60 % 60, d*3600 % 60)
for vis in range(3):
    try:
        d = json.load(urllib.request.urlopen(f'https://ssd-api.jpl.nasa.gov/sb_ident.api?mpc-code={c}&obs-time={t}&fov-ra-center={hms}&fov-dec-center={dms}&fov-ra-hwidth={h}&fov-dec-hwidth={h}&two-pass=true&suppress-first-pass=true&mag-required=true&vmag-lim={vm}', timeout=600)); break
    except Exception as e: d = dict(error=repr(e), body=getattr(e, 'read', lambda: b'')().decode()[:400]); print(d, flush=True)
json.dump(d, open(out, 'w'), indent=0); print(d.get('fields_second')); [print(x) for x in d.get('data_second_pass', [])]
