"""JPL small-body identification, no class filter, for the first position of each night of A11 (field 0.5 x 0.5 deg), and known distant objects as controls.  jpl_nights.py FILE.psv OUT.json
Controls: place of a known distant object from Horizons at three of the same times; the service must name it. One request at a time.
Nights of 2017 and 2018: no class filter. Earlier nights: the server needs over 5 minutes without a filter and the connection is cut, so the comets and every asteroid class except the middle main belt (MBA, the largest) are asked in turn. For all classes together, main belt included, the first (rough) pass is read without a filter, and the objects in it that move slower than 8 arcsec an hour are listed; A11 moves under 4. A part that fails is named."""
import requests, json, sys, time, re, os
UA = {'User-Agent': 'research-client'}; HW = .25
def hms(ra, dec): h = ra / 15; s = round(h * 360000); a = round(abs(dec) * 36000); return '%02d-%02d-%05.2f' % (s // 360000, s // 6000 % 60, s % 6000 / 100), ('M' if dec < 0 else '') + '%02d-%02d-%04.1f' % (a // 36000, a // 600 % 60, a % 600 / 10)
PARTS = [{'sb-kind': 'c'}] + [{'sb-class': c} for c in ('TNO', 'CEN', 'TJN', 'IEO', 'ATE', 'APO', 'AMO', 'MCA', 'IMB', 'OMB', 'PAA', 'HYA', 'AST')]
def rough(t, ra, dec, code):
    a, d = hms(ra, dec); P = {'mpc-code': code, 'obs-time': t[:19], 'fov-ra-center': a, 'fov-dec-center': d, 'fov-ra-hwidth': HW, 'fov-dec-hwidth': HW, 'two-pass': 'false'}
    j = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=P, headers=UA, timeout=280).json(); L = j['data_first_pass']; S = [x for x in L if (float(x[7])**2 + float(x[8])**2)**.5 < 8]
    N = lambda x: dict(name=x[0], sep_deg=round(float(x[5]) / 3600, 2), error_deg=[round(float(q) / 3600, 2) for q in x[9:11]], rate=[float(x[7]), float(x[8])]); S.sort(key=lambda x: float(x[5])); near = [x for x in L if float(x[5]) < 900]
    return dict(all_classes=len(L), slower_than_8_arcsec_an_hour=len(S), nearest_slow=[N(x) for x in S[:4]], rough_place_within_15_arcmin=len(near), of_these_slow=sum(float(x[5]) < 900 for x in S))
def parts(t, ra, dec, code):
    R = []
    for p in PARTS:
        try: r = ident(t, ra, dec, code, p); R.append(dict(part=p, n=r['objects_in_field'] or 0, seconds=r['seconds'], message=r['message'])); r0 = r; L = r['found']
        except Exception as e: R.append(dict(part=p, failed=type(e).__name__)); L = []
        R[-1]['_'] = L; print('  ', p, {k: v for k, v in R[-1].items() if k != '_'}, flush=True); time.sleep(1)
    F = sorted((x for r in R for x in r.pop('_')), key=lambda x: x['sep_arcsec']); return dict(time=t, station=code, ra=ra, dec=dec, half_width_deg=HW, objects_in_field=len(F), seconds=sum(r.get('seconds', 0) for r in R), found=F, parts=R, message=None)
def ident(t, ra, dec, code, extra={}):
    a, d = hms(ra, dec); P = {'mpc-code': code, 'obs-time': t[:19], 'fov-ra-center': a, 'fov-dec-center': d, 'fov-ra-hwidth': HW, 'fov-dec-hwidth': HW, 'two-pass': 'true', 'suppress-first-pass': 'true', **extra}; t0 = time.time()
    r = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=P, headers=UA, timeout=900); r.raise_for_status(); j = r.json(); f = j.get('fields_second'); k = {n: i for i, n in enumerate(f or [])}
    L = [dict(name=x[0], sep_arcsec=float(x[5]), V=x[6], ra_rate=float(x[7]), dec_rate=float(x[8])) for x in j.get('data_second_pass', [])]
    return dict(time=t, station=code, ra=ra, dec=dec, half_width_deg=HW, objects_in_field=j.get('n_second_pass'), seconds=round(time.time() - t0), found=sorted(L, key=lambda x: x['sep_arcsec']), message=j.get('message') or j.get('warning'))
def horizons(name, t, code):
    P = dict(format='json', COMMAND=f"'{name};'", EPHEM_TYPE="'OBSERVER'", CENTER=f"'{code}@399'", TLIST=f"'{t[:19].replace('T', ' ')}'", QUANTITIES="'1'", ANG_FORMAT="'DEG'", OBJ_DATA="'NO'", CSV_FORMAT="'YES'")
    x = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=P, headers=UA, timeout=120).json()['result']; m = re.search(r'\$\$SOE\s*(.*?)\s*\$\$EOE', x, re.S); q = [y.strip() for y in m.group(1).split(',')]; q = [float(y) for y in q[1:] if re.fullmatch(r'[-+]?\d+\.\d+', y)]; return q[0], q[1]
if __name__ == '__main__':
    N = {}
    for l in open(sys.argv[1]):
        if l.startswith('|TMOA11'): q = l.split('|'); N.setdefault(q[5][:10], (q[5], float(q[6]), float(q[7]), q[4]))
    N = sorted(N.values()); out = json.load(open(sys.argv[2])) if os.path.exists(sys.argv[2]) else dict(nights={}, controls={})
    save = lambda: json.dump(out, open(sys.argv[2], 'w'), indent=1); C = [('136199', N[0]), ('2012 VP113', N[4]), ('2013 FT28', N[-1]), ('2015 TG387', N[-3])]
    J = [('controls', n, x) for n, x in C] + [('nights', x[0][:10], x) for x in N[::-1]]
    for w, n, (t, ra, dec, c) in J:
        if n in out[w]: continue
        try:
            if w == 'controls': ra, dec = horizons(n, t, c)
            r = ident(t, ra, dec, c) if t > '2017' else ident(t, ra, dec, c, {'sb-class': 'TNO'}) if w == 'controls' else {**parts(t, ra, dec, c), 'rough_pass_all_classes': rough(t, ra, dec, c)}; print('   ', r.get('rough_pass_all_classes')); out[w][n] = r; print(time.strftime('%T', time.gmtime()), w, n, c, r['seconds'], 's in field', r['objects_in_field'], r['found'][:2], flush=True); save()
        except Exception as e: print(w, n, 'failed', repr(e)[:300], flush=True); time.sleep(20)
