"""CADC SSOIS list by orbit, all telescopes (read only). python ssois.py NAME Y1 Y2 OUT.tsv"""
import sys, json, requests, eph, numpy as np
nm, a, b, out = sys.argv[1:5]; F_ = dict(s17='s17_orbit8.json', p4='peak4_orbit3.json', peak3='peak3_orbit.json').get(nm); o = json.load(open(eph.ROOT + '/results/archive/' + F_))
y = (int(a) + int(b)) / 2 + .5; t = 2451544.5 + (y - 2000) * 365.25; f = eph.integrate([o['state']], o['epoch'], t, t); S = np.r_[f([t])[0, 0], (f([t + .5]) - f([t - .5]))[0, 0]]; e = eph.elements(S, t)      # osculating at the middle of the span
p = dict(lang='en', search='orbel', epoch=f'{t:.5f}', a=f"{e['a']:.7f}", e=f"{e['e']:.7f}", i=f"{e['i']:.6f}", longi=f"{e['node']:.6f}", peri=f"{e['peri']:.6f}", anom=f"{e['M']:.6f}", epoch1=f'{a} 01 01', epoch2=f'{b} 12 31', eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
for k in range(4):
    try:
        r = requests.get('https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/cadcbin/ssos/ssosclf.pl', params=p, timeout=(15, 200))
        if r.text.startswith('Image'): open(out, 'w').write(r.text); print(nm, a, b, r.text.count('\n') - 1); break
        print('bad', r.text[:300])
    except Exception as x: print(type(x).__name__)
