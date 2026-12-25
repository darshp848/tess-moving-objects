"""Orbit from positions that count (images alone), then places on dates.  pred4.py POSITIONS.json LIST.json  ; LIST = [[name, utc middle, station, band, seconds, 5-sigma depth], ...]
prints a table for p4/pred and writes S/pred_NAME.json for the measuring programs."""
import sys, os, json, numpy as np, core, ours, path; from astropy.time import Time
S = os.environ['S']
def orbit(P): g = ours.ground(P); fr, p, c, ok, V = ours.solve(g); return ours.pack('P4', g, fr, p, c, ok, V, len(P))
COL = dict(path.COL, g=.6, J=-1.3, R=-.2, B=1.2)
if __name__ == '__main__':
    P = json.load(open(sys.argv[1])); L = json.load(open(sys.argv[2])); o = orbit(P); print('Orbit: %d positions, %s to %s; chi-square %.1f of %d, a %.3f, e %.4f, i %.3f' % (len(P), P[0]['utc_mid'][:10], P[-1]['utc_mid'][:10], o['chi2'], o['dof'], o['el']['a'], o['el']['e'], o['el']['i']), file=sys.stderr)
    g = path.geom(o, [ours.iso(p['utc_mid']) for p in P], 'W84'); v = [p['mag'] - q['dm'] for p, q in zip(P, g) if p['band'] in 'ri']; h = float(np.median(v)); out = {}
    print('| Image | Middle, UTC | Band, s | RA | Dec | 1 sigma, arcsec (long x short, angle) | Region: half length x half width, arcsec | Expected mag | Expected S/N |\n|---|---|---|---|---|---|---|---|---|')
    for n, t, s, b, x, d in L:
        q = path.geom(o, [Time(t).jd], s)[0]; m = h + q['dm'] + COL.get(b, 0); hl, hw = max(1.5, 6 * q['long']), max(1.5, 6 * q['short']); sn = 5 * 10**(.4 * (d - m)); out[n] = dict(band=b, utc=t, stn=s, ra=q['ra'], dec=q['dec'], long=q['long'], short=q['short'], pa=q['pa'], hl=hl, hw=hw, mag=m, sn=sn)
        print(f"| {n} | {t[:19]} | {b}, {x} | {q['ra']:.6f} | {q['dec']:+.6f} | {q['long']:.2f} x {q['short']:.2f}, {q['pa']:.0f} deg | {hl:.1f} x {hw:.1f} | {m:.1f} | {sn:.0f} |")
    json.dump(out, open(S + '/pred_new.json', 'w'), indent=1); json.dump(dict(o, F=o['F']), open(S + '/orbit_now.json', 'w'))
