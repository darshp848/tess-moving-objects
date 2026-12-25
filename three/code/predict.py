"""Table of predicted places. predict.py ORBITS.json OBJ FACTOR LIST.json  (LIST: [[name, utc of the middle, station, band, seconds, depth], ...])"""
import sys, os, json, numpy as np, core, ours, path; from astropy.time import Time
O = json.load(open(sys.argv[1])); k = sys.argv[2]; f = float(sys.argv[3]); L = json.load(open(sys.argv[4])); J = json.load(open(os.path.dirname(ours.HERE) + '/positions.json')); h, _ = path.H0(k, O[k], J)
print('| Image | Middle, UTC | Band, s | RA | Dec | 1 sigma, arcsec (long x short, angle) | Searched: half length x half width | Expected mag | Expected S/N |\n|---|---|---|---|---|---|---|---|---|')
for n, t, s, b, x, d in L: q = path.geom(O[k], [Time(t).jd], s)[0]; m = h + q['dm'] + path.COL[b]; print(f"| {n} | {t[:19]} | {b}, {x} | {q['ra']:.6f} | {q['dec']:+.6f} | {q['long']:.2f} x {q['short']:.2f}, {q['pa']:.0f} deg | {max(1.5, 3*f*q['long']):.1f} x {max(1.5, 3*f*q['short']):.1f} | {m:.1f} | {'%.0f' % (5 * 10**(.4 * (d - m))) if d else '?'} |")
