"""Re-measure used positions. remeasure.py"""
import sys, json; sys.path.insert(0, '/root/work/rev'); import dec
U = [('p1', '180713g', 'ls-dr11', 'decam-754681-N3', 290.010837, -38.829492, 22.04), ('p1', '221009z', 'ls-dr11', 'decam-1139789-S22', 299.402531, -38.407480, 21.77), ('p1', '230617r', 'ls-dr11', 'decam-1215273-S5', 304.483469, -38.045210, None), ('p1', '190606g', 'ls-dr11', 'decam-862704-S6', 293.816377, -38.594054, 22.06),
     ('p2', '210921z', 'ls-dr11', 'decam-1035464-S29', 296.307832, -38.330837, None), ('p2', '190623z', 'ls-dr11', 'decam-865583-S19', 292.623265, -39.261563, 21.26), ('p2', '190606g', 'ls-dr11', 'decam-862704-N16', 293.103392, -39.130232, 21.97),
     ('p3', '190601g', 'ls-dr11', 'decam-860520-S18', 289.283923, -39.355756, 23.06), ('p3', '190607g', 'ls-dr11', 'decam-863154-N16', 289.127914, -39.420210, 23.06), ('p3', '190731r', 'ls-dr11', 'decam-880890-S31', 287.364351, -39.747070, 22.15)]
out = []
for k, n, y, c, ra, de, mag in U:
    if len(sys.argv) > 1 and k not in sys.argv[1:]: continue
    try:
        im = dec.Im(y, c); x, yy = im.xy(ra, de); t = im.tie(x, yy); m = im.measure(ra, de, 1.0); m.update(k=k, n=n, mjd=im.mjd, band=im.band, rec_mag=mag, tie_n=t[3], tie_err=t[4])
        print(k, n, c, 'mjd %.5f' % im.mjd, 'tie E %.2f N %.2f (%d stars, err %.3f)' % (t[0], t[1], t[3], t[4]), 'S/N peak %.1f flux %.1f' % (m['sn_peak'], m.get('sn_flux') or 0), 'mine-record E %.2f N %.2f' % (m.get('dE', 9), m.get('dN', 9)), 'width/stars %.2f' % m.get('width_ratio', 0), 'mag %.2f (record %s)' % (m.get('mag') or 0, mag), 'depth5 %.2f' % m['depth5'], 'x %.0f y %.0f' % (m['x'], m['y']), flush=True)
        o, nl = dec.others(ra, de, n[:6], 4); m['others'] = o; print('    other nights (of %d listed):' % nl, o, flush=True); out.append(m)
    except Exception as e: print(k, n, 'ERROR', str(e)[:200], flush=True)
    json.dump(out, open('/root/work/rev/remeasure_%s.json' % '_'.join(sys.argv[1:] or ['all']), 'w'), default=str)
