"""Claim 5: the record's DECam sources measured again with my code."""
import sys, json; sys.path.insert(0, '/root/work/rev'); import dec
U = [('181002a', 'decam-779928-S25', 35.08341, 32.14224), ('181002b', 'decam-779929-S30', 35.08337, 32.14218), ('181103', 'decam-790272-S23', 34.29851, 31.97801), ('181104', 'decam-790582-S23', 34.27265, 31.96983), ('140813', 'decam-347513-N6', 27.13856, 29.40398)]; out = []
for n, c, ra, de in U:
    for y in ('ls-dr10', 'ls-dr11', 'ls-dr9-north', 'ls-dr9'):
        try: im = dec.Im(y, c); break
        except Exception as e: im = None; err = str(e)[:80]
    if im is None: print(n, 'no image', err, flush=True); continue
    try:
        x, yy = im.xy(ra, de); t = im.tie(x, yy); m = im.measure(ra, de, 1.0); out.append([im.mjd, m.get('ra'), m.get('dec'), 0.1, n, im.band])
        print(n, y, c, 'band', im.band, 'mid MJD %.5f exp %s' % (im.mjd, im.exp), 'tie E %.2f N %.2f (%d stars)' % (t[0], t[1], t[3]), 'S/N %.1f' % m['sn_peak'], 'mine %.6f %.6f' % (m.get('ra', 0), m.get('dec', 0)), 'mine-record E %.2f N %.2f' % (m.get('dE', 9), m.get('dN', 9)), 'width/stars %.2f' % m.get('width_ratio', 0), 'mag(header zp) %.2f depth %.2f' % (m.get('mag') or 0, m['depth5']), flush=True)
        if n in ('181103', '140813'):
            o, nl = dec.others(ra, de, n, 3); print('    other nights (of %d):' % nl, o, flush=True)
    except Exception as e: print(n, 'ERROR', str(e)[:200], flush=True)
    json.dump(out, open('/root/work/rev/s18_decam_mine.json', 'w'), default=float)
